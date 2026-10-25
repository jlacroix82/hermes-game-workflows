"""Adversarial process/identity tests; deterministic fixtures are not LLM-quality proof."""
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from game_workflows import evolution as ev


EVALUATOR = '''import hashlib,json,pathlib,sys
request=json.loads(pathlib.Path(sys.argv[1]).read_text())
root=pathlib.Path(request['source_dir'])
data=json.loads((root/request['artifact']).read_text())
if data.get('drift'): (root/request['artifact']).write_text('changed')
digest=hashlib.sha256()
for path in sorted(root.rglob('*')):
 if path.is_file():
  digest.update(path.relative_to(root).as_posix().encode()+b'\\0')
  digest.update(bytes.fromhex(hashlib.sha256(path.read_bytes()).hexdigest()))
result={'schema_version':1,'case_id':request['case']['id'],
 'source_sha256':digest.hexdigest(),
 'artifact_sha256':hashlib.sha256((root/request['artifact']).read_bytes()).hexdigest(),
 'checks':[{'id':'valid','passed':data['ok'],'fatal':True},
           {'id':'intact','passed':data.get('soft',True),'fatal':False}],
 'metrics':{'quality':data['score']+request['case']['seed']*.01}}
if data.get('lie'): result['source_sha256']='0'*64
if data.get('prose'): result['checks'][0]['passed']='PASS: everything is good'
if data.get('missing'): result['checks']=[]
if data.get('infinite'): result['metrics']['quality']=float('nan')
pathlib.Path(sys.argv[2]).write_text(json.dumps(result))
'''

CANDIDATE = '''import json,pathlib,sys
request=json.loads(pathlib.Path(sys.argv[1]).read_text())
root=pathlib.Path(request['source_dir'])
plan=PLAN
data=plan[min(request['generation']-1,len(plan)-1)]
(root/request['artifact']).write_text(json.dumps(data))
(root/'feedback-received.json').write_text(json.dumps(request['training_feedback']))
pathlib.Path(sys.argv[2]).write_text(json.dumps({'schema_version':1,'status':'complete',
 'source_dir':str(root),'artifact':request['artifact']}))
'''


class EvolutionTests(unittest.TestCase):
    def setUp(self):
        # A configurable test-owned location also works in Windows file sandboxes
        # whose advertised system TEMP is not writable by nested child processes.
        self.temporary = tempfile.TemporaryDirectory(prefix='evolution-test-',dir=Path(__file__).resolve().parent)
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / 'source'
        self.source.mkdir()
        (self.source / 'value.json').write_text(json.dumps({'score':10,'ok':True}))
        self.evaluator = self.root / 'evaluate.py'
        self.evaluator.write_text(EVALUATOR)
        self.generator = self.root / 'repair.py'
        self.plan([{'score':100,'ok':False},{'score':12,'ok':True},{'score':13,'ok':True}])
        self.contract_file = self.root / 'contract.json'
        self.contract = {'schema_version':1,
                         'cases':[{'id':'train-case','split':'training','seed':7,'budget':10},
                                  {'id':'unseen-case','split':'heldout','seed':91,'budget':10}],
                         'metrics':{'quality':{'direction':'max','min_delta':1}},
                         'required_checks':['valid','intact'], 'config':{'mode':'matched'}}
        self.contract_file.write_text(json.dumps(self.contract))
        worker = lambda file: {'file':str(file),'command':[sys.executable,'-I','-B','{worker}','{request}','{result}']}
        self.spec = {'schema_version':1,'source_dir':str(self.source),'artifact':'value.json',
                     'contract_file':str(self.contract_file),'evaluator':worker(self.evaluator),
                     'candidate':worker(self.generator),'allow_local_commands':True,
                     'limits':{'max_generations':3,'max_elapsed_seconds':30,
                               'worker_timeout_seconds':3,'max_output_bytes':100000}}
        self.spec_path = self.root / 'spec.json'
        self.output = self.root / 'attempts'

    def plan(self, entries):
        self.generator.write_text(CANDIDATE.replace('PLAN',repr(entries)))

    def run_trial(self):
        self.spec_path.write_text(json.dumps(self.spec))
        return ev.run_evolution(self.spec_path,self.output)

    def resume(self, result):
        self.spec['resume_from'] = Path(result['attempt_dir']).name
        return self.run_trial()

    def receipts(self, result):
        return [json.loads(path.read_text()) for path in sorted(Path(result['attempt_dir']).glob('generation-*/receipt.json'))]

    def test_three_generation_failure_repair_evaluation_selection(self):
        original=(self.source/'value.json').read_bytes()
        result=self.run_trial()
        self.assertEqual(3,result['selected_generation'])
        self.assertEqual([False,True,True],[r['accepted'] for r in self.receipts(result)])
        self.assertEqual('check_regression',self.receipts(result)[0]['reason'])
        self.assertEqual(original,(self.source/'value.json').read_bytes())
        self.assertEqual(3,json.loads(Path(result['proposal']).read_text())['generation'])

    def test_heldout_never_in_training_feedback_and_matched_inputs(self):
        result=self.run_trial()
        attempt=Path(result['attempt_dir'])
        for path in attempt.glob('generation-*/repair/request.json'):
            request=json.loads(path.read_text())
            self.assertEqual(['train-case'],[x['case_id'] for x in request['training_feedback']])
            self.assertNotIn('unseen-case',path.read_text())
            self.assertNotIn('contract_file',request)
        for path in attempt.glob('generation-*/evaluation/case-*/request.json'):
            request=json.loads(path.read_text())
            case=next(x for x in self.contract['cases'] if x['id']==request['case']['id'])
            self.assertEqual(case,request['case'])
            self.assertEqual(self.contract['config'],request['config'])

    def test_inconclusive_and_regressions_preserve_good_baseline(self):
        self.plan([{'score':10,'ok':True},{'score':9,'ok':True},{'score':20,'ok':True,'soft':False}])
        result=self.run_trial()
        self.assertEqual(0,result['selected_generation'])
        self.assertEqual(['inconclusive','metric_regression','check_regression'],[r['reason'] for r in self.receipts(result)])

    def test_improvement_below_threshold_is_inconclusive(self):
        self.plan([{'score':10.5,'ok':True}])
        result=self.run_trial()
        self.assertEqual(0,result['selected_generation'])

    def test_prose_is_not_actual_check(self):
        self.plan([{'score':50,'ok':True,'prose':True}])
        result=self.run_trial()
        self.assertEqual(0,result['selected_generation'])
        self.assertIn('Malformed actual check',self.receipts(result)[0]['error'])

    def test_missing_checks_rejected(self):
        self.plan([{'score':50,'ok':True,'missing':True}])
        self.assertEqual(0,self.run_trial()['selected_generation'])

    def test_nonfinite_metrics_rejected(self):
        self.plan([{'score':50,'ok':True,'infinite':True}])
        result=self.run_trial()
        self.assertEqual(0,result['selected_generation'])
        self.assertIn('Non-finite',self.receipts(result)[0]['error'])

    def test_hash_lie_rejected(self):
        self.plan([{'score':50,'ok':True,'lie':True}])
        result=self.run_trial()
        self.assertEqual(0,result['selected_generation'])
        self.assertIn('exact case/source/artifact',self.receipts(result)[0]['error'])

    def test_source_mutation_by_evaluator_rejected(self):
        self.plan([{'score':50,'ok':True,'drift':True}])
        result=self.run_trial()
        self.assertEqual(0,result['selected_generation'])
        self.assertIn('changed source/artifact',self.receipts(result)[0]['error'])

    def test_fatal_baseline_failure_stops_before_candidates(self):
        (self.source/'value.json').write_text(json.dumps({'score':10,'ok':False}))
        with self.assertRaisesRegex(ev.EvolutionError,'Baseline has a fatal'):
            self.run_trial()
        self.assertFalse(list(self.output.glob('*/generation-*')))

    def test_changed_contract_invalidates_resume(self):
        result=self.run_trial()
        self.contract['config']['mode']='different'
        self.contract_file.write_text(json.dumps(self.contract))
        with self.assertRaisesRegex(ev.EvolutionError,'invalidated'):
            self.resume(result)

    def test_checkpoint_content_corruption_invalidates_resume(self):
        result=self.run_trial()
        path=Path(result['attempt_dir'])/'checkpoint.json'
        value=json.loads(path.read_text())
        value['next_generation']=1
        path.write_text(json.dumps(value))
        with self.assertRaisesRegex(ev.EvolutionError,'Checkpoint content is corrupt'):
            self.resume(result)

    def test_heldout_failure_rejects_training_winner(self):
        self.evaluator.write_text(EVALUATOR.replace("pathlib.Path(sys.argv[2]).write_text", "if request['case']['split']=='heldout' and data['score']>20: result['checks'][0]['passed']=False\npathlib.Path(sys.argv[2]).write_text"))
        self.plan([{'score':30,'ok':True}])
        result=self.run_trial()
        self.assertEqual(0,result['selected_generation'])
        self.assertEqual('check_regression',self.receipts(result)[0]['reason'])

    def test_average_gain_cannot_hide_heldout_metric_regression(self):
        self.evaluator.write_text(EVALUATOR.replace("pathlib.Path(sys.argv[2]).write_text", "if data.get('onlytrain'): result['metrics']['quality'] += 100 if request['case']['split']=='training' else -3\npathlib.Path(sys.argv[2]).write_text"))
        self.plan([{'score':12,'ok':True,'onlytrain':True}])
        result=self.run_trial()
        self.assertEqual(0,result['selected_generation'])
        self.assertEqual('metric_regression',self.receipts(result)[0]['reason'])

    def test_worker_environment_does_not_inherit_credentials(self):
        self.plan([{'score':15,'ok':True}])
        self.generator.write_text(self.generator.read_text()+"\nimport os\n(root/'environment.json').write_text(json.dumps(dict(os.environ)))\n")
        with patch.dict(os.environ,{'OPENAI_API_KEY':'must-not-copy','AWS_SECRET_ACCESS_KEY':'also-private'}):
            result=self.run_trial()
        proposal=json.loads(Path(result['proposal']).read_text())
        environment=json.loads((Path(proposal['source_dir'])/'environment.json').read_text())
        self.assertNotIn('OPENAI_API_KEY',environment)
        self.assertNotIn('AWS_SECRET_ACCESS_KEY',environment)
        self.assertIn('private',environment['HOME'])

    def test_selected_predecessor_mutation_is_fatal(self):
        text=CANDIDATE.replace('PLAN',repr([{'score':12,'ok':True}]))
        text+="\nif request['generation']==2:\n (root.parent.parent/'generation-001/source/value.json').write_text('{}')\n"
        self.generator.write_text(text)
        with self.assertRaisesRegex(ev.EvolutionError,'Selected source/artifact drifted'):
            self.run_trial()

    def test_corrupt_baseline_receipt_invalidates_resume(self):
        result=self.run_trial()
        (Path(result['attempt_dir'])/'baseline.json').write_text('{}')
        with self.assertRaisesRegex(ev.EvolutionError,'receipt is corrupt'):
            self.resume(result)

    def test_corrupt_candidate_evaluation_invalidates_resume(self):
        result=self.run_trial()
        (Path(result['attempt_dir'])/'generation-001/evaluation.json').write_text('{}')
        with self.assertRaisesRegex(ev.EvolutionError,'Evaluation receipt is corrupt'):
            self.resume(result)

    def test_changed_selected_artifact_invalidates_resume(self):
        result=self.run_trial()
        proposal=json.loads(Path(result['proposal']).read_text())
        (Path(proposal['source_dir'])/'value.json').write_text('{}')
        with self.assertRaisesRegex(ev.EvolutionError,'drifted'):
            self.resume(result)

    def test_checkpoint_resume_retains_failed_training_feedback(self):
        atomic=ev._atomic_json
        def interrupted(path,value):
            atomic(path,value)
            if path.name=='checkpoint.json' and value.get('next_generation')==2:
                raise RuntimeError('simulated coordinator interruption')
        with patch.object(ev,'_atomic_json',side_effect=interrupted):
            with self.assertRaisesRegex(RuntimeError,'interruption'):
                self.run_trial()
        attempt=next(self.output.glob('attempt-*'))
        result=self.resume({'attempt_dir':str(attempt)})
        self.assertEqual(3,result['selected_generation'])
        request=json.loads((attempt/'generation-002/repair/request.json').read_text())
        self.assertGreater(request['training_feedback'][0]['metrics']['quality'],100)

    def test_resume_completed_does_not_execute_again(self):
        result=self.run_trial()
        self.assertEqual(result['selected_generation'],self.resume(result)['selected_generation'])
        self.assertEqual(3,len(self.receipts(result)))

    def test_attempt_paths_are_unique_and_previous_evidence_preserved(self):
        one=self.run_trial()
        two=self.run_trial()
        self.assertNotEqual(one['attempt_dir'],two['attempt_dir'])
        self.assertTrue(Path(one['proposal']).exists())

    def test_timeout_cleans_owned_descendant(self):
        marker=self.root/'unowned-marker.txt'
        child="import pathlib,time; time.sleep(1); pathlib.Path("+repr(str(marker))+").write_text('escaped')"
        self.generator.write_text("import subprocess,sys,time\nsubprocess.Popen([sys.executable,'-c',"+repr(child)+"])\ntime.sleep(10)\n")
        self.spec['limits'].update(max_generations=1,worker_timeout_seconds=.25)
        result=self.run_trial()
        self.assertEqual(0,result['selected_generation'])
        receipt=self.receipts(result)[0]
        self.assertIn('timeout',receipt['error'])
        process=json.loads(next(Path(result['attempt_dir']).glob('generation-*/repair/process.json')).read_text())
        self.assertTrue(process['owned_process_cleanup'])
        time.sleep(1.2)
        self.assertFalse(marker.exists())

    def test_output_limit_rejects_fast_worker(self):
        self.generator.write_text("print('x'*1000000)\n")
        self.spec['limits'].update(max_generations=1,max_output_bytes=1024)
        result=self.run_trial()
        self.assertEqual(0,result['selected_generation'])
        self.assertIn('output_limit',self.receipts(result)[0]['error'])

    def test_global_wall_budget_stops_before_generation_limit(self):
        self.generator.write_text('import time\ntime.sleep(10)\n')
        self.spec['limits'].update(max_generations=100,max_elapsed_seconds=.8,worker_timeout_seconds=.5)
        result=self.run_trial()
        self.assertEqual('time_budget',result['stop_reason'])
        self.assertLess(result['evaluated_generations'],100)

    def test_protected_source_mutation_is_fatal(self):
        self.generator.write_text("import pathlib\npathlib.Path("+repr(str(self.source/'value.json'))+").write_text('{}')\n")
        with self.assertRaisesRegex(ev.EvolutionError,'Frozen.*drifted'):
            self.run_trial()

    def test_evaluator_drift_during_candidate_is_fatal(self):
        self.generator.write_text("import pathlib\npathlib.Path("+repr(str(self.evaluator))+").write_text('# replaced')\n")
        with self.assertRaisesRegex(ev.EvolutionError,'Frozen.*drifted'):
            self.run_trial()

    def test_unsupported_shell_interpreter_flags_fail_closed(self):
        for command in ([sys.executable,'-c','{worker}','{request}','{result}'],
                        ['python','{worker}','{request}','{result}'],
                        ['cmd.exe','/c','{worker}','{request}','{result}']):
            with self.subTest(command=command):
                self.spec['candidate']['command']=command
                with self.assertRaises(ev.EvolutionError): self.run_trial()

    def test_missing_explicit_command_optin_fails_closed(self):
        self.spec['allow_local_commands']=False
        with self.assertRaisesRegex(ev.EvolutionError,'explicit'):
            self.run_trial()

    def test_source_cannot_contain_output(self):
        self.output=self.source/'experiments'
        with self.assertRaisesRegex(ev.EvolutionError,'inside source'):
            self.run_trial()

    def test_duplicate_json_keys_and_unknown_fields_rejected(self):
        self.spec_path.write_text('{"schema_version":1,"schema_version":1}')
        with self.assertRaisesRegex(ev.EvolutionError,'Duplicate'):
            ev.run_evolution(self.spec_path,self.output)
        self.spec['cloud_fallback']=True
        with self.assertRaisesRegex(ev.EvolutionError,'Expected fields'):
            self.run_trial()

    def test_only_training_contract_rejected(self):
        self.contract['cases'].pop()
        self.contract_file.write_text(json.dumps(self.contract))
        with self.assertRaisesRegex(ev.EvolutionError,'heldout'):
            self.run_trial()

    def test_rollback_pointer_readback_and_original_preservation(self):
        result=self.run_trial()
        restored=ev.rollback_proposal(Path(result['attempt_dir']))
        self.assertEqual(2,restored['generation'])
        self.assertEqual(restored,json.loads(Path(result['proposal']).read_text()))
        self.assertEqual(10,json.loads((self.source/'value.json').read_text())['score'])

    def test_promotion_readback_failure_restores_previous_proposal(self):
        atomic=ev._atomic_json
        failed=False
        def corrupt_once(path,value):
            nonlocal failed
            atomic(path,value)
            if path.name=='proposal.json' and value.get('generation')==2 and not failed:
                failed=True
                path.write_text('{}')
        with patch.object(ev,'_atomic_json',side_effect=corrupt_once):
            result=self.run_trial()
        # Generation 2's failed promotion did not become the comparison baseline.
        self.assertFalse(self.receipts(result)[1]['accepted'])
        self.assertEqual(3,result['selected_generation'])
        self.assertEqual(3,json.loads(Path(result['proposal']).read_text())['generation'])


if __name__=='__main__':
    unittest.main()
