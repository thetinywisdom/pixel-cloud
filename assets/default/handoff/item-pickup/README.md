# Item pickup: redrawn frames

    The pick-up sequence in the same layout as the original handoff: **51 x 34 px cells, anchor (24.5, 31)**,
    transparent PNG, same palette. 24 frames, 8.14 s if played straight through.

    The frames in `frames/` contain **no item**. `timeline.json` gives an `itemAnchor` for every frame, so the game
    can draw any item there: on the ground between the feet, in the mitten, or on the head. `frames-with-pebble/`
    and the preview GIF show the result with the pebble.

    ## What changed from the stand-in frames

    - The back-view squat, reach, grab and rise are drawn from the character model: the body drops and squashes,
      the knees go out, and both hands come down to the item under the body.
    - A "look down" frame was added after the cloud turns its back.
    - The cloud carries on round to face you (225, 270, 315 degrees) instead of turning back the way it came, so
      the hand holding the item is on the near side and the item stays visible through the turn.
    - One item size everywhere (the pebble is 4 x 3 px).
    - An in-between frame was added for lifting the item to the head, plus a settle frame.

    ## Clips

    | Clip | Frames | Use |
    |---|---|---|
    | pickup | 1-14 | Play once |
    | show | 15-17 | Loop while the cloud talks |
    | keep | 18-20 | Play once if the user keeps the item |
    | carry | 21-24 | Loop instead of idle while it carries the item |
    