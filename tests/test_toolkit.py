from pathlib import Path
import ast
import contextlib
import ctypes
import errno
import hashlib
import io
import importlib.util
import json
import os
import stat
import struct
import subprocess
import sys
import tempfile
import time
import types
import unittest
from unittest.mock import patch
import zipfile

from game_workflows.files import Refused, atomic_json, read_json, tree
from game_workflows.install import install, recover, rollback
from game_workflows.repository import package, verify

ROOT = Path(__file__).resolve().parents[1]

class ToolkitTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="toolkit-test-", dir=ROOT.parent)
        self.root = Path(self.temp.name)
        self.profile = self.root / "Hermes profile"
        self.profile.mkdir()
        (self.profile / "config.yaml").write_text("model: untouched\n")
        self.source = self.root / "source"
        self.source.mkdir()
        for name in ("game-dev-workstream", "game-pipeline-builder", "game-launch-marketing"):
            p = self.source / name; p.mkdir()
            (p / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Test fixture\n---\nOriginal\n")
        self.original = tree(self.profile)

    def tearDown(self): self.temp.cleanup()

    def public_fixture(self):
        import shutil
        repo = self.root / "public-repository"
        shutil.copytree(self.source, repo / "skills")
        (repo / "README.md").write_text("# Fixture repository\n")
        return repo

    def abrupt(self, action, stage, *, profile=None, receipt=None):
        profile = profile or self.profile
        script = self.root / ("interrupt-" + str(len(list(self.root.glob("interrupt-*.py")))) + ".py")
        script.write_text(
            "import os,sys\nfrom pathlib import Path\n"
            "sys.path.insert(0,sys.argv[1])\nimport game_workflows.install as module\n"
            "module._fault=lambda value: os._exit(73) if value==sys.argv[5] else None\n"
            "if sys.argv[4]=='install': module.install(Path(sys.argv[2]),Path(sys.argv[3]),execute=True)\n"
            "elif sys.argv[4]=='recover': module.recover(Path(sys.argv[2]),execute=True)\n"
            "else: module.rollback(Path(sys.argv[2]),Path(sys.argv[6]),execute=True)\n")
        process = subprocess.run([sys.executable,"-I","-B",str(script),str(ROOT / "src"),
                                  str(profile),str(self.source),action,stage,str(receipt or "unused")],
                                 stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                 timeout=20,creationflags=0x08000000 if os.name=="nt" else 0)
        self.assertEqual(73,process.returncode,process.stderr.decode(errors="replace"))

    def new_profile(self, name):
        profile = self.root / name
        profile.mkdir()
        (profile / "config.yaml").write_bytes(b"model: preserve-exactly\r\n")
        return profile

    def feedback_source(self):
        helper = self.source / "game-pipeline-builder/scripts/feedback_helper.py"
        helper.parent.mkdir(parents=True,exist_ok=True)
        helper.write_text("def record_feedback(path):\n path.write_text('feedback recorded')\n return 'version one'\n")
        return helper

    def import_feedback(self, path):
        spec = importlib.util.spec_from_file_location("fixture_feedback_helper",path)
        module = importlib.util.module_from_spec(spec)
        with patch.object(sys,"dont_write_bytecode",False): spec.loader.exec_module(module)
        module.record_feedback(self.root / "feedback-record.txt")
        self.assertTrue(list((path.parent / "__pycache__").glob("*.pyc")))
        return module

    def test_duplicate_json_rejected(self):
        p = self.root / "bad.json"; p.write_text('{"a":1,"a":2}')
        with self.assertRaises(Refused): read_json(p)

    def test_nonfinite_json_rejected(self):
        p = self.root / "bad.json"; p.write_text('{"a":NaN}')
        with self.assertRaises(Refused): read_json(p)

    def test_plan_is_readonly_including_missing_profile(self):
        self.assertEqual(install(self.profile, self.source)["action"], "plan-only")
        self.assertEqual(tree(self.profile), self.original)
        missing = self.root / "missing"
        install(missing, self.source)
        self.assertFalse(missing.exists())

    def test_first_install_rollback_retains_content(self):
        installed = install(self.profile, self.source, execute=True)
        self.assertEqual((self.profile / "config.yaml").read_text(), "model: untouched\n")
        self.assertEqual(tree(Path(installed["destination"])), tree(self.source))
        rollback(self.profile, Path(installed["receipt"]), execute=True)
        self.assertFalse(Path(installed["destination"]).exists())
        self.assertTrue((Path(installed["receipt"]).parent / "rolled-back-installation").is_dir())

    def test_update_and_two_recovery_steps(self):
        first = install(self.profile, self.source, execute=True)
        baseline = tree(Path(first["destination"]))
        (self.source / "game-dev-workstream" / "extra.md").write_text("revision")
        second = install(self.profile, self.source, execute=True)
        rollback(self.profile, Path(second["receipt"]), execute=True)
        self.assertEqual(tree(Path(first["destination"])), baseline)
        rollback(self.profile, Path(first["receipt"]), execute=True)
        self.assertFalse(Path(first["destination"]).exists())

    def test_unowned_destination_rejected_without_touching(self):
        active = self.profile / "skills/hermes-game-workflows"; active.mkdir(parents=True)
        (active / "manual.txt").write_text("keep")
        before = tree(self.profile)
        with self.assertRaises(Refused): install(self.profile, self.source, execute=True)
        self.assertEqual(tree(self.profile), before)

    def test_manual_changes_block_update_and_rollback(self):
        first = install(self.profile, self.source, execute=True)
        active = Path(first["destination"])
        (active / "manual.txt").write_text("keep")
        before = tree(self.profile)
        with self.assertRaises(Refused): install(self.profile, self.source, execute=True)
        with self.assertRaises(Refused): rollback(self.profile, Path(first["receipt"]), execute=True)
        self.assertEqual(tree(self.profile), before)

    def test_bytecompiled_skill_source_and_runtime_caches_do_not_change_canonical_identity(self):
        import game_workflows.install as installer
        helper = self.feedback_source()
        self.import_feedback(helper)  # Real source byte-compilation, as pip does.
        cache = helper.parent / "__pycache__"
        (cache / "legacy.pyo").write_bytes(b"generated legacy cache")
        (cache / "manual-note.md").write_text("preserve this manual source document")
        (helper.parent / "manual.pyc").write_bytes(b"outside cache namespace: preserve")
        (cache / "manual-subdirectory").mkdir()
        (cache / "manual-subdirectory/manual.pyc").write_bytes(b"not an immediate Python cache")
        canonical = installer._skill_tree(self.source)
        self.assertLess(len(canonical),len(tree(self.source)))
        first = install(self.profile,self.source,execute=True)
        active = Path(first["destination"])
        first_receipt = Path(first["receipt"]).read_bytes()
        self.assertEqual(canonical,read_json(Path(first["receipt"]))["installed_manifest"])
        installed_helper = active / helper.relative_to(self.source)
        self.assertFalse(list((installed_helper.parent / "__pycache__").glob("*.pyc")))
        self.assertFalse((installed_helper.parent / "__pycache__/legacy.pyo").exists())
        self.import_feedback(installed_helper)  # Runtime import creates a new .pyc.
        self.assertEqual("plan-only",install(self.profile,self.source)["action"])
        helper.write_text(helper.read_text()+"\nIMPROVEMENT = 'second version changes length'\n")
        second = install(self.profile,self.source,execute=True)
        self.import_feedback(active / helper.relative_to(self.source))
        rollback(self.profile,Path(second["receipt"]),execute=True)
        self.assertEqual(canonical,installer._skill_tree(active))
        self.assertEqual(first_receipt,Path(first["receipt"]).read_bytes())
        self.assertEqual("preserve this manual source document",(active / "game-pipeline-builder/scripts/__pycache__/manual-note.md").read_text())
        self.assertEqual(b"outside cache namespace: preserve",(active / "game-pipeline-builder/scripts/manual.pyc").read_bytes())
        self.assertEqual(b"not an immediate Python cache",(active / "game-pipeline-builder/scripts/__pycache__/manual-subdirectory/manual.pyc").read_bytes())
        self.assertEqual("model: untouched\n",(self.profile / "config.yaml").read_text())

    def test_manual_noncache_file_inside_cache_directory_blocks_mutation(self):
        helper = self.feedback_source()
        first = install(self.profile,self.source,execute=True)
        active = Path(first["destination"])
        self.import_feedback(active / helper.relative_to(self.source))
        note = active / "game-pipeline-builder/scripts/__pycache__/manual-note.txt"
        note.write_text("unregistered work must remain")
        before = tree(self.profile)
        with self.assertRaises(Refused): install(self.profile,self.source,execute=True)
        with self.assertRaises(Refused): rollback(self.profile,Path(first["receipt"]),execute=True)
        self.assertEqual(before,tree(self.profile))
        self.assertEqual("unregistered work must remain",note.read_text())

    def test_legacy_cache_inclusive_receipts_remain_unchanged_and_recoverable(self):
        helper = self.feedback_source()
        first = install(self.profile,self.source,execute=True)
        active,receipt_path = Path(first["destination"]),Path(first["receipt"])
        self.import_feedback(active / helper.relative_to(self.source))
        # Model the earlier cache-inclusive version without changing production
        # receipt files: this fixture owns both historical receipt and pointer.
        legacy_manifest = tree(active)
        receipt = read_json(receipt_path)
        receipt["installed_manifest"] = legacy_manifest
        atomic_json(receipt_path,receipt)
        pointer_path = self.profile / ".game-workflows/active.json"
        pointer = read_json(pointer_path)
        pointer.update(manifest=legacy_manifest,receipt_sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest())
        atomic_json(pointer_path,pointer)
        historical_receipt,historical_pointer = receipt_path.read_bytes(),pointer_path.read_bytes()
        next((active / "game-pipeline-builder/scripts/__pycache__").glob("*.pyc")).write_bytes(b"runtime regenerated cache")
        self.assertEqual("plan-only",install(self.profile,self.source)["action"])
        helper.write_text(helper.read_text()+"\nREVISION = 2\n")
        second = install(self.profile,self.source,execute=True)
        rollback(self.profile,Path(second["receipt"]),execute=True)
        self.assertEqual(historical_receipt,receipt_path.read_bytes())
        self.assertEqual(historical_pointer,pointer_path.read_bytes())
        self.assertEqual("plan-only",install(self.profile,self.source)["action"])

    def test_interrupted_update_recovery_ignores_only_runtime_bytecode(self):
        import game_workflows.install as installer
        helper = self.feedback_source()
        first = install(self.profile,self.source,execute=True)
        active = Path(first["destination"])
        self.import_feedback(active / helper.relative_to(self.source))
        before = installer._skill_tree(active)
        old_receipt = Path(first["receipt"]).read_bytes()
        helper.write_text(helper.read_text()+"\nCANDIDATE = 'new runtime cache'\n")
        self.abrupt("install","after-promoting")
        self.import_feedback(active / helper.relative_to(self.source))
        self.assertEqual("restored-pretransaction",recover(self.profile,execute=True)["action"])
        self.assertEqual(before,installer._skill_tree(active))
        self.assertEqual(old_receipt,Path(first["receipt"]).read_bytes())
        self.assertEqual("plan-only",install(self.profile,self.source)["action"])

    def test_receipt_tamper_refused(self):
        installed = install(self.profile, self.source, execute=True)
        receipt = Path(installed["receipt"])
        data = read_json(receipt); data["backup"] = str(self.root)
        atomic_json(receipt, data)
        with self.assertRaises(Refused): rollback(self.profile, receipt, execute=True)

    def test_failed_promotion_restores_previous(self):
        first = install(self.profile, self.source, execute=True)
        before = tree(Path(first["destination"]))
        import game_workflows.install as installer
        original = installer.atomic_json
        def fail_receipt(path, data):
            if path.name == "receipt.json": raise OSError("injected receipt disk failure")
            return original(path, data)
        with patch.object(installer, "atomic_json", side_effect=fail_receipt):
            with self.assertRaises(OSError): install(self.profile, self.source, execute=True)
        self.assertEqual(tree(Path(first["destination"])), before)
        self.assertEqual(install(self.profile, self.source)["action"], "plan-only")

    def test_backup_rename_failure_does_not_move_original_out_of_active(self):
        import game_workflows.install as installer
        first = install(self.profile, self.source, execute=True)
        active = Path(first["destination"])
        before = tree(active)
        pointer = self.profile / ".game-workflows/active.json"
        old_pointer = pointer.read_bytes()
        rename = installer._rename_once
        def fail_backup(path, destination):
            if path == active: raise PermissionError("injected backup rename failure")
            return rename(path, destination)
        with patch.object(installer, "_rename_once", fail_backup):
            with self.assertRaises(PermissionError): install(self.profile, self.source, execute=True)
        self.assertEqual(before, tree(active))
        self.assertEqual(old_pointer, pointer.read_bytes())

    def test_first_pointer_postwrite_failure_restores_absence(self):
        import game_workflows.install as installer
        atomic = installer.atomic_json
        def fail_after_write(path, data):
            atomic(path, data)
            if path.name == "active.json": raise OSError("injected postreplace failure")
        with patch.object(installer, "atomic_json", side_effect=fail_after_write):
            with self.assertRaises(OSError): install(self.profile, self.source, execute=True)
        self.assertFalse((self.profile / ".game-workflows/active.json").exists())
        self.assertFalse((self.profile / "skills/hermes-game-workflows").exists())
        self.assertEqual(install(self.profile, self.source)["action"], "plan-only")

    def test_update_pointer_postwrite_failure_restores_exact_pointer(self):
        first = install(self.profile, self.source, execute=True)
        pointer = self.profile / ".game-workflows/active.json"
        old_pointer = pointer.read_bytes()
        before = tree(Path(first["destination"]))
        (self.source / "game-dev-workstream/extra.md").write_text("new")
        import game_workflows.install as installer
        atomic = installer.atomic_json
        def fail_after_write(path, data):
            atomic(path, data)
            if path.name == "active.json": raise OSError("injected postreplace failure")
        with patch.object(installer, "atomic_json", side_effect=fail_after_write):
            with self.assertRaises(OSError): install(self.profile, self.source, execute=True)
        self.assertEqual(old_pointer, pointer.read_bytes())
        self.assertEqual(before, tree(Path(first["destination"])))

    def test_corrupt_pointer_readback_restores_original(self):
        first = install(self.profile, self.source, execute=True)
        pointer = self.profile / ".game-workflows/active.json"
        previous = pointer.read_bytes()
        import game_workflows.install as installer
        atomic = installer.atomic_json
        def corrupt(path, data):
            atomic(path, {} if path.name == "active.json" else data)
        with patch.object(installer, "atomic_json", side_effect=corrupt):
            with self.assertRaises(Refused): install(self.profile, self.source, execute=True)
        self.assertEqual(previous, pointer.read_bytes())
        self.assertEqual(install(self.profile, self.source)["action"], "plan-only")

    def test_rollback_postwrite_failure_restores_current_pointer_and_bytes(self):
        first = install(self.profile, self.source, execute=True)
        (self.source / "game-dev-workstream/extra.md").write_text("new")
        second = install(self.profile, self.source, execute=True)
        pointer = self.profile / ".game-workflows/active.json"
        previous = pointer.read_bytes()
        before = tree(Path(second["destination"]))
        import game_workflows.install as installer
        atomic = installer.atomic_json
        def fail_after_write(path, data):
            atomic(path, data)
            if path.name == "active.json": raise OSError("rollback postreplace failure")
        with patch.object(installer, "atomic_json", side_effect=fail_after_write):
            with self.assertRaises(OSError): rollback(self.profile, Path(second["receipt"]), execute=True)
        self.assertEqual(previous, pointer.read_bytes())
        self.assertEqual(before, tree(Path(second["destination"])))
        # A subsequent normal retry is still recoverable.
        rollback(self.profile, Path(second["receipt"]), execute=True)
        self.assertEqual(tree(Path(first["destination"])), read_json(Path(first["receipt"]))["installed_manifest"])

    def test_rollback_receipt_failure_restores_first_install(self):
        first = install(self.profile, self.source, execute=True)
        pointer = self.profile / ".game-workflows/active.json"
        previous = pointer.read_bytes()
        before = tree(Path(first["destination"]))
        import game_workflows.install as installer
        atomic = installer.atomic_json
        def fail_receipt(path, data):
            atomic(path, data)
            if path.name == "rollback.json": raise OSError("rollback receipt failure")
        with patch.object(installer, "atomic_json", side_effect=fail_receipt):
            with self.assertRaises(OSError): rollback(self.profile, Path(first["receipt"]), execute=True)
        self.assertEqual(previous, pointer.read_bytes())
        self.assertEqual(before, tree(Path(first["destination"])))
        self.assertFalse((Path(first["receipt"]).parent / "rollback.json").exists())

    def test_receipt_tamper_also_blocks_update_plan(self):
        installed = install(self.profile, self.source, execute=True)
        Path(installed["receipt"]).write_text('{}')
        with self.assertRaises(Refused): install(self.profile, self.source)

    def test_lock_contention_refused(self):
        state = self.profile / ".game-workflows"; state.mkdir()
        (state / "install.lock").mkdir()
        with self.assertRaises(Refused): install(self.profile, self.source, execute=True)

    def test_transient_sharing_denial_retry_is_bounded_and_never_overwrites(self):
        import game_workflows.install as installer
        source, target = self.root / "move-source", self.root / "move-target"
        source.write_bytes(b"preserve")
        rename = installer._rename_once
        failures = 0
        def transient(path, destination):
            nonlocal failures
            if failures < 2:
                failures += 1
                raise PermissionError("transient native sharing denial")
            return rename(path, destination)
        with patch.object(installer, "_rename_once", transient): installer._move(source,target)
        self.assertEqual(b"preserve",target.read_bytes())
        source.write_bytes(b"new")
        with self.assertRaises(Refused): installer._move(source,target)
        self.assertEqual(b"preserve",target.read_bytes())
        started = time.monotonic()
        with patch.object(installer,"_rename_once",side_effect=PermissionError("persistent denial")):
            with self.assertRaises(PermissionError): installer._move(source,self.root / "blocked-target")
        self.assertLess(time.monotonic()-started,2)
        self.assertEqual(b"new",source.read_bytes())

    def test_abrupt_first_install_recovery_preserves_config_and_absence(self):
        original_config = (self.profile / "config.yaml").read_bytes()
        original_source = tree(self.source)
        self.abrupt("install","after-promoting")
        interrupted = tree(self.profile)
        inspection = recover(self.profile)
        self.assertEqual("stale",inspection["writer_lock"])
        self.assertEqual(interrupted,tree(self.profile))
        result = recover(self.profile,execute=True)
        self.assertEqual("restored-pretransaction",result["action"])
        self.assertFalse((self.profile / "skills/hermes-game-workflows").exists())
        self.assertFalse((self.profile / ".game-workflows/active.json").exists())
        self.assertEqual(original_config,(self.profile / "config.yaml").read_bytes())
        self.assertEqual(original_source,tree(self.source))
        retained_receipt = Path(result["receipt"])
        before = retained_receipt.read_bytes()
        self.assertEqual("no-pending-transaction",recover(self.profile,execute=True)["action"])
        self.assertEqual(before,retained_receipt.read_bytes())

    def test_abrupt_update_recovery_at_each_rename_and_pointer_stage(self):
        for stage in ("after-moving-previous","after-promoting","after-writing-pointer"):
            with self.subTest(stage=stage):
                profile = self.new_profile("update-"+stage)
                first = install(profile,self.source,execute=True)
                active, pointer = Path(first["destination"]), profile / ".game-workflows/active.json"
                before, pointer_before = tree(active), pointer.read_bytes()
                receipt_before = Path(first["receipt"]).read_bytes()
                config_before = (profile / "config.yaml").read_bytes()
                (self.source / "game-dev-workstream/revision.md").write_text(stage)
                self.abrupt("install",stage,profile=profile)
                with self.assertRaisesRegex(Refused,"Interrupted"): install(profile,self.source)
                result = recover(profile,execute=True)
                self.assertEqual("restored-pretransaction",result["action"])
                self.assertEqual(before,tree(active))
                self.assertEqual(pointer_before,pointer.read_bytes())
                self.assertEqual(receipt_before,Path(first["receipt"]).read_bytes())
                self.assertEqual(config_before,(profile / "config.yaml").read_bytes())
                self.assertEqual("plan-only",install(profile,self.source)["action"])

    def test_abrupt_committed_update_is_verified_then_finalized(self):
        first = install(self.profile,self.source,execute=True)
        old_receipt = Path(first["receipt"]).read_bytes()
        (self.source / "game-dev-workstream/revision.md").write_text("accepted update")
        self.abrupt("install","committed")
        after = tree(Path(first["destination"]))
        result = recover(self.profile,execute=True)
        self.assertEqual("finalized-committed-transaction",result["action"])
        self.assertEqual(tree(self.source),after)
        self.assertEqual(after,tree(Path(first["destination"])))
        self.assertEqual(old_receipt,Path(first["receipt"]).read_bytes())

    def test_abrupt_recovery_itself_can_be_resumed_without_overwrites(self):
        first = install(self.profile,self.source,execute=True)
        active = Path(first["destination"])
        before = tree(active)
        old_receipt = Path(first["receipt"]).read_bytes()
        (self.source / "game-dev-workstream/revision.md").write_text("candidate")
        self.abrupt("install","after-promoting")
        self.abrupt("recover","recovery-restore-backup")
        self.assertFalse(active.exists())
        result = recover(self.profile,execute=True)
        self.assertEqual("restored-pretransaction",result["action"])
        self.assertEqual(before,tree(active))
        self.assertEqual(old_receipt,Path(first["receipt"]).read_bytes())

    def test_persistent_recovery_rename_denial_retains_backup_then_explicit_retry(self):
        first = install(self.profile,self.source,execute=True)
        active, before = Path(first["destination"]),tree(Path(first["destination"]))
        pointer = self.profile / ".game-workflows/active.json"
        old_pointer = pointer.read_bytes()
        (self.source / "game-dev-workstream/revision.md").write_text("candidate")
        import game_workflows.install as installer
        atomic, rename = installer.atomic_json,installer._rename_once
        def deny_recovery(path,destination):
            if path.parent.name=="backups" and destination==active:
                raise PermissionError("injected persistent recovery sharing denial")
            return rename(path,destination)
        def fail_receipt(path,data):
            if path.name=="receipt.json": raise OSError("injected receipt failure")
            atomic(path,data)
        with patch.object(installer,"_rename_once",deny_recovery), patch.object(installer,"atomic_json",side_effect=fail_receipt):
            with self.assertRaisesRegex(Refused,"Automatic recovery incomplete"):
                install(self.profile,self.source,execute=True)
        self.assertTrue((self.profile / ".game-workflows/pending.json").exists())
        self.assertTrue(list((self.profile / ".game-workflows/backups").glob("*")))
        self.assertEqual("restored-pretransaction",recover(self.profile,execute=True)["action"])
        self.assertEqual(before,tree(active))
        self.assertEqual(old_pointer,pointer.read_bytes())

    def test_destination_file_created_after_preflight_is_not_overwritten(self):
        import game_workflows.install as installer
        source,target = self.root / "racing-source",self.root / "racing-target"
        source.write_bytes(b"original source")
        native = installer._rename_once
        def race(path,destination):
            destination.write_bytes(b"outside content")
            native(path,destination)
        with patch.object(installer,"_rename_once",race):
            with self.assertRaises(Refused): installer._move(source,target)
        self.assertEqual(b"original source",source.read_bytes())
        self.assertEqual(b"outside content",target.read_bytes())

    def test_destination_directory_created_after_preflight_is_not_replaced(self):
        import game_workflows.install as installer
        source,target = self.root / "racing-source-dir",self.root / "racing-target-dir"
        source.mkdir()
        (source / "content.txt").write_text("original")
        native = installer._rename_once
        def race(path,destination):
            destination.mkdir()
            native(path,destination)
        with patch.object(installer,"_rename_once",race):
            with self.assertRaises((Refused,FileExistsError,PermissionError)):
                installer._move(source,target)
        self.assertEqual("original",(source / "content.txt").read_text())
        self.assertEqual([],list(target.iterdir()))

    def test_darwin_writer_identity_uses_header_layout_and_exact_start_timestamp(self):
        import game_workflows.install as installer
        from unittest.mock import Mock
        def native(pid,flavor,arg,buffer,size):
            self.assertEqual((4321,3,0,136),(pid,flavor,arg,size))
            raw = bytearray(136)
            struct.pack_into("<I",raw,12,pid)
            struct.pack_into("<QQ",raw,120,1_700_000_001,654321)
            ctypes.memmove(buffer,bytes(raw),size)
            return size
        function = Mock(side_effect=native)
        with patch.object(ctypes,"CDLL",return_value=types.SimpleNamespace(proc_pidinfo=function)) as loader:
            self.assertEqual("1700000001:654321",installer._darwin_identity(4321))
        loader.assert_called_once_with("/usr/lib/libproc.dylib",use_errno=True)
        self.assertEqual(ctypes.c_uint64,function.argtypes[2])

    def test_darwin_writer_identity_refuses_partial_denied_or_mismatched_records(self):
        import game_workflows.install as installer
        from unittest.mock import Mock
        for mode,expected in (("partial","unknown"),("denied","unknown"),("missing",None),("wrong-pid","unknown")):
            with self.subTest(mode=mode):
                def native(pid,flavor,arg,buffer,size):
                    if mode in ("denied","missing"):
                        ctypes.set_errno(errno.ESRCH if mode=="missing" else errno.EACCES)
                        return 0
                    raw = bytearray(136)
                    struct.pack_into("<I",raw,12,pid+1 if mode=="wrong-pid" else pid)
                    struct.pack_into("<QQ",raw,120,1700000001,9)
                    ctypes.memmove(buffer,bytes(raw),size)
                    return 120 if mode=="partial" else size
                function = Mock(side_effect=native)
                with patch.object(ctypes,"CDLL",return_value=types.SimpleNamespace(proc_pidinfo=function)):
                    self.assertEqual(expected,installer._darwin_identity(4321))

    def test_abrupt_rollback_recovery_restores_current_then_allows_retry(self):
        for stage in ("after-retaining-installation","after-restoring-previous","after-writing-pointer"):
            with self.subTest(stage=stage):
                profile = self.new_profile("rollback-"+stage)
                first = install(profile,self.source,execute=True)
                first_manifest = tree(Path(first["destination"]))
                (self.source / "game-dev-workstream/revision.md").write_text(stage)
                second = install(profile,self.source,execute=True)
                active, pointer = Path(second["destination"]),profile / ".game-workflows/active.json"
                before,pointer_before = tree(active),pointer.read_bytes()
                receipts_before = {Path(item["receipt"]):Path(item["receipt"]).read_bytes() for item in (first,second)}
                config_before = (profile / "config.yaml").read_bytes()
                self.abrupt("rollback",stage,profile=profile,receipt=Path(second["receipt"]))
                self.assertEqual("restored-pretransaction",recover(profile,execute=True)["action"])
                self.assertEqual(before,tree(active))
                self.assertEqual(pointer_before,pointer.read_bytes())
                self.assertEqual(config_before,(profile / "config.yaml").read_bytes())
                for path,raw in receipts_before.items(): self.assertEqual(raw,path.read_bytes())
                rollback(profile,Path(second["receipt"]),execute=True)
                self.assertEqual(first_manifest,tree(active))

    def test_recovery_refuses_active_or_unknown_writer(self):
        import game_workflows.install as installer
        state = self.profile / ".game-workflows"
        state.mkdir()
        with installer.lock(state):
            self.assertEqual("active",recover(self.profile)["writer_lock"])
            with self.assertRaisesRegex(Refused,"active"): recover(self.profile,execute=True)
        (state / "install.lock").mkdir()
        self.assertEqual("unknown",recover(self.profile)["writer_lock"])
        with self.assertRaisesRegex(Refused,"unidentifiable"): recover(self.profile,execute=True)

    def test_recovery_refuses_manual_changes_and_keeps_backup_and_journal(self):
        first = install(self.profile,self.source,execute=True)
        (self.source / "game-dev-workstream/revision.md").write_text("candidate")
        self.abrupt("install","after-promoting")
        active = Path(first["destination"])
        (active / "manual.txt").write_text("must remain")
        with self.assertRaisesRegex(Refused,"manual/unrecognized"): recover(self.profile,execute=True)
        self.assertEqual("must remain",(active / "manual.txt").read_text())
        self.assertTrue((self.profile / ".game-workflows/pending.json").exists())
        self.assertTrue(list((self.profile / ".game-workflows/backups").glob("*")))

    def test_corrupt_journal_is_rejected_before_recovery_mutation(self):
        self.abrupt("install","after-promoting")
        pending = read_json(self.profile / ".game-workflows/pending.json")
        Path(pending["journal"]).write_text('{}')
        before = tree(self.profile)
        with self.assertRaisesRegex(Refused,"journal changed"): recover(self.profile,execute=True)
        self.assertEqual(before,tree(self.profile))

    def test_archive_exact_readback_and_no_overwrite(self):
        archive = self.root / "release.zip"
        repo = self.public_fixture()
        receipt = package(repo, archive)
        self.assertEqual(receipt["files"], 4)
        manifest = archive.with_suffix(".zip.manifest.json")
        self.assertEqual(verify(archive, manifest)["files"], receipt["files"])
        with self.assertRaises(Refused): package(repo, archive)

    def test_archive_hash_mismatch(self):
        archive = self.root / "release.zip"; package(self.public_fixture(), archive)
        with archive.open("ab") as f: f.write(b"changed")
        with self.assertRaises(Refused): verify(archive, archive.with_suffix(".zip.manifest.json"))

    def test_generated_archive_cannot_become_public_source_input(self):
        repo = self.public_fixture()
        with self.assertRaisesRegex(Refused, "public source inputs"):
            package(repo, repo / "docs/accidental-release.zip")

    def test_late_source_addition_refuses_package_acceptance(self):
        import shutil
        repo = self.root / "repository"
        shutil.copytree(self.source, repo / "skills")
        archive = self.root / "changing.zip"
        write = zipfile.ZipFile.writestr
        inserted = False
        def change_source(zipped, member, data, *args, **kwargs):
            nonlocal inserted
            value = write(zipped, member, data, *args, **kwargs)
            if not inserted:
                inserted = True
                (repo / "README.md").write_text("late addition")
            return value
        with patch.object(zipfile.ZipFile, "writestr", change_source):
            with self.assertRaisesRegex(Refused, "Source changed"):
                package(repo, archive)
        self.assertTrue(archive.exists())
        self.assertFalse(archive.with_suffix(".zip.manifest.json").exists())

    def test_archive_ambiguous_portable_names_rejected(self):
        for index, names in enumerate((("docs/a.txt", "docs/A.txt"), ("docs//a.txt",), ("docs/a.txt.",), ("docs/AUX.txt",))):
            with self.subTest(names=names):
                directory = self.root / ("portable-" + str(index))
                directory.mkdir()
                archive = directory / "portable.zip"
                with zipfile.ZipFile(archive, "x") as z:
                    for name in names: z.writestr(name, b"x")
                manifest = directory / "manifest.json"
                atomic_json(manifest, {"schema_version":1,"archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                            "files": {name: {"bytes":1,"sha256":hashlib.sha256(b"x").hexdigest()} for name in names}})
                with self.assertRaises(Refused): verify(archive, manifest)

    def test_bundled_evaluator_cannot_be_shadowed_by_cached_generic_package(self):
        import game_workflows.cli as cli
        import sys
        fake = types.ModuleType("evals.runner")
        before = list(sys.path)
        with patch.dict(sys.modules, {"evals":types.ModuleType("evals"),"evals.runner":fake}):
            actual = cli._eval_module("runner")
        self.assertNotEqual(fake, actual)
        self.assertEqual(Path(actual.__file__).resolve(), (ROOT / "evals/runner.py").resolve())
        self.assertEqual(before, sys.path)

    def test_evaluate_failed_report_returns_nonzero(self):
        import game_workflows.cli as cli
        module = types.SimpleNamespace(run_suite=lambda *args, **kwargs: {"status":"failed"})
        with patch.object(cli, "_eval_module", return_value=module), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(1, cli.main(["evaluate","--output",str(self.root / "report")]))

    def test_rebuilt_wheel_data_does_not_keep_deleted_files(self):
        import shutil
        # Execute only our build command class with a stdlib fake base: this
        # verifies file promotion without requiring setuptools in runtime tests.
        syntax = ast.parse((ROOT / "setup.py").read_text())
        command = next(node for node in syntax.body if isinstance(node, ast.ClassDef))
        code = compile(ast.Module(body=[command],type_ignores=[]), "setup.py", "exec")
        source = self.root / "build-source"
        for name in ("skills", "evals", "examples"):
            (source / name).mkdir(parents=True)
            (source / name / "keep.txt").write_text(name)
        (source / "examples/.git").mkdir()
        (source / "examples/.git/private-config").write_text("do not bundle")
        (source / "examples/runner.log").write_text("private diagnostics")
        namespace = {"build_py":type("Base",(),{"run":lambda self:None}),"Path":Path,
                     "shutil":shutil,"__file__":str(source / "setup.py")}
        exec(code, namespace)
        builder = namespace["BundleData"]()
        builder.build_lib = str(self.root / "build-lib")
        builder.run()
        target = Path(builder.build_lib) / "game_workflows/data"
        (target / "evals/deleted-oracle.txt").write_text("stale")
        builder.run()
        self.assertFalse((target / "evals/deleted-oracle.txt").exists())
        self.assertFalse((target / "examples/.git").exists())
        self.assertFalse((target / "examples/runner.log").exists())
        self.assertEqual("skills", (target / "skills/keep.txt").read_text())

    def test_archive_traversal_rejected(self):
        archive = self.root / "bad.zip"
        raw = b"bad"
        with zipfile.ZipFile(archive, "x") as z: z.writestr("../escape", raw)
        manifest = self.root / "manifest.json"
        atomic_json(manifest, {"schema_version":1,"archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                    "files": {"../escape": {"bytes":3, "sha256":hashlib.sha256(raw).hexdigest()}}})
        with self.assertRaises(Refused): verify(archive, manifest)

    def test_hardlinked_pointer_rejected(self):
        installed = install(self.profile, self.source, execute=True)
        pointer = self.profile / ".game-workflows/active.json"
        try: os.link(pointer, self.root / "linked.json")
        except OSError: self.skipTest("OS denied hardlink creation")
        with self.assertRaises(Refused): install(self.profile, self.source)

    def test_symlink_source_rejected(self):
        target = self.source / "game-dev-workstream/SKILL.md"
        try: (self.source / "linked").symlink_to(target)
        except OSError: self.skipTest("OS denied link creation")
        with self.assertRaises(Refused): install(self.profile, self.source)

if __name__ == "__main__": unittest.main()
