# Memo: device positions from the low-magnification plate photo and the microscope photo (2026-11-29)

Chinese version: `2026-11-29_photo_registration_memo_zh.md`.

## Problem

The low-magnification photo has to show the four corners of the riser, so the sample area in the middle is very blurred, and it is hard to find on it the same points as on the microscope photo. The device coordinates (D1, D2) are passed from one photo to the other through these point pairs, and that is where the error comes from.

## Today's evidence (gating plate, `20261129.json`, SRn 120 / SRz 0, SN -0.053)

| | file coordinates u / v (mm) | found by the beam u / v (mm) | Δu | Δv |
|---|---|---|---|---|
| D1 | 3.187 / 4.534 | 3.003 / 4.659 | -0.184 | +0.125 |
| D2 | -2.663 / 1.152 | -2.669 / 1.184 | -0.006 | +0.032 |

- D1–D2 distance: 6.757 mm in the file, 6.652 mm measured, -0.105 mm. An insertion error of the plate (shift plus in-plane rotation) does not change the distance between two points, so at least about 0.1 mm comes from the device coordinates themselves.
- The direction D1→D2 differs by 1.46°. This is not a pure scale error, so perspective cannot explain all of it.
- Photo `20261117_120106.JPG`: about 453 px/mm, 0.1 mm ≈ 45 px.

## Possible remedies (most recommended first)

1. **Keep the camera fixed and take two photos with different focus.**
   - The first focused on the four riser corners, for the registration; the second focused on the sample surface (1 mm higher), for the devices.
   - The camera does not move, so the registration of the first photo applies directly to the second.
   - Refocusing changes the magnification slightly (focus breathing); check it on the substrate edges.
   - With focus stacking, a single photo is sharp everywhere.

2. **Use large structures for the point pairs and fit many points instead of finding single points.**
   - The ring of the gold turntable: take edge points all around it on both photos and fit the centre; blur hardly affects it.
   - The straight substrate edges: fit each whole edge with a line; the intersection of two edges is the substrate corner.
   - These are clear in the low-magnification photo, to a few pixels; the turntable centre and the substrate corners also fix the orientation.
   - The program currently takes clicked points one by one; if this works, a "circle / line fit" could be added.

3. **Perspective and height correction.**
   - With an ordinary (non-telecentric) lens, a plane h higher is magnified by about 1 + h/L (L the lens-to-sample distance). With L only a few tens of mm, h = 1 mm moves a point a few mm from the photo centre by tens of µm.
   - The program already has a 3-D registration (`align_register_photo_3d`, plus the back-plate or tab top corners, at least 6 points).
   - Today's D1, D2 errors are not only a scale error, so this explains at most part of it.

4. **In the end the beam position decides.**
   - After finding a device in SPEM, write it back with *Found here*; from then on the position measured by the beam is used.
   - Positions found by the beam after this insertion: D1 (3.003, 4.659), D2 (-2.669, 1.184) (model coordinates of the 11-27 21:54:18 configuration).
   - Each substrate needs two or more beam-measured points to correct both its shift and its rotation.

## To decide

- Try 1 or 2 first? They can be combined: 1 makes the photo sharp, 2 makes the point pairs precise.
- Should a circle / line-fit point-pair function be added to the program?
- Is it worth measuring the working distance L of the microscope to estimate the perspective term?
