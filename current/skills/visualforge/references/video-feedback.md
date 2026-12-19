# Local video review on x213

Use a private working directory with a disposable project copy in game/.
Run only on approved hardware. Set HERMES_HOME to a separate profile with
the local model, native vision enabled and reviewed skills installed.
The profile and temporary working directory are not a security sandbox.
Use trusted prompts and media. Verify model availability before starting.

1. Capture matched Godot playthroughs from the same input and seed at a
   fixed timestep. Record actual post-draw state, including route, frame
   number, tick, phase, lane, score, shield, x, roll, pitch and cam. The
   included comparison expects zero-based frames and paired CSV and MP4
   files sharing each prefix. Adapt signals to your own game and units.
2. Cut a short MP4 with context before and after an event. Preserve the
   original. Use FFmpeg reverse on a copy for a blind direction check.
   Keep analysis clips under 8 MB. The session helper forwards only local
   chat and model-list requests to the x213 Qwen endpoint on port 18997.
   It attaches the MP4 via video_url to user content bearing [LOCAL_MP4].
   The CLI must support custom OpenAI-compatible chat and file tools.
3. Include [LOCAL_MP4] in the prompt file. Ask for observable motion first,
   with no file reads or edits. Run independent critic sessions for both
   directions. Require the attachment hash and check observed direction
   against telemetry. Never infer timing or a score from overlaid frame IDs.
   Do not claim native video evaluation if only stills were processed.
4. Give the editor one symptom and measurable acceptance criteria. Limit
   it to one function where possible. Check the diff and exit status.
   Keep original code intact. Recheck replay, state restoration, motion
   limits, capture quality and the actual shipped pack separately.

    python /path/to/video_session.py turn.mp4 critique.txt critic
    python /path/to/video_session.py turn.mp4 improve.txt edit
    python /path/to/motion_review.py before after

The comparison uses OpenCV and NumPy. It checks decoded length, resolution,
FPS and state fields. Use --states and --signals for other schemas.
Peak adjacent pixel change is a diagnostic, not a quality score.
Inspect paired turns in real time and slow motion. Watch for a passed
obstacle obscuring the next move. Animate an assembled row as a parent,
preserve children, and test full visibility through the scoring tick.
Compare first response, settling time, overshoot and reversals together.
