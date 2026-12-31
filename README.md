# QuickAlignment (ANTARES, SOLEIL)

Find your samples on the ANTARES sample stage in minutes, turn them without losing them, and keep them in focus.

| | program | what it is for | who |
|---|---|---|---|
| 🔎 | [**QuickAlignment**](QuickAlignment/) | photo of the plate → sample positions (ST, SZ, SN) → rotations, optic focus | users |
| 🧪 | [**RealSampleCalibration**](RealSampleCalibration/) | calibrate the stage on one feature of a real sample | beamline staff |
| 🤖 | [**Agent**](Agent/) | optional: the same computations for an AI assistant (MCP) | – |

## Documentation

| Document | Audience | Links |
|---|---|---|
| **ANTARES Beamtime Video Guide** (YouTube) | New users | [**Watch in English (YouTube)**](https://www.youtube.com/watch?v=VFJbFAk4Uqk) · [**Regarder en français (YouTube)**](https://www.youtube.com/watch?v=N4eC7SN2pRo) |
| **QuickAlignment — User Guide** | Users | [**Interactive HTML (animated GIFs)**](https://dingpei1995.github.io/ANTARES-stage-alignment/QuickAlignment/docs/QuickAlignment_user_guide_en.html) · [PDF](QuickAlignment/docs/pdf/QuickAlignment_user_guide_en.pdf) · [Markdown](QuickAlignment/docs/USER_GUIDE_en.md) |
| **Photo-Alignment Walkthrough** (3 photo methods & beamline tips) | Users | [PDF](QuickAlignment/docs/pdf/QuickAlignment_photo_alignment_walkthrough_en.pdf) |
| **Correction Buttons Reference** (*Fine tunings*, *Correct SN*, *Centre piezo*, *Braid pull-back*) | Users | [Markdown](docs/correction_buttons_en.md) |
| **RealSampleCalibration — Beamline Staff Guide** | Beamline staff | [**Interactive HTML**](https://dingpei1995.github.io/ANTARES-stage-alignment/RealSampleCalibration/docs/RealSampleCalibration_staff_guide_en.html) · [PDF](RealSampleCalibration/docs/pdf/RealSampleCalibration_staff_guide_en.pdf) · [Markdown](RealSampleCalibration/docs/STAFF_GUIDE_en.md) |
| **Calibration Measurement Protocol** | Beamline staff | [Markdown](RealSampleCalibration/docs/protocol.md) |
| **Technical References & Configs** | Developers / Staff | [QuickAlignment](QuickAlignment/README.md) · [RealSampleCalibration](RealSampleCalibration/README.md) · [Configs](configs/README.md) |
| **AI Assistant (MCP Agent)** | Optional | [Setup & Overview](Agent/README.md) · [API Reference](src/quickalignment/agent/API.md) |

<p align="center">
  <a href="https://www.youtube.com/watch?v=VFJbFAk4Uqk">
    <img src="docs/images/beamtime_guide_thumb_en.png" width="76%" alt="Watch the ANTARES Beamtime Video Guide on YouTube (English)">
  </a>
</p>
<p align="center"><sub>ANTARES Beamtime Video Guide — <a href="https://www.youtube.com/watch?v=VFJbFAk4Uqk">Watch in English (YouTube)</a> · <a href="https://www.youtube.com/watch?v=N4eC7SN2pRo">Version française (YouTube)</a></sub></p>

## What QuickAlignment does

The beam spot is micrometric, the sample plate 18 × 15.5 mm, and every rotation of SRn / SRz moves the sample away
from the beam and out of focus. QuickAlignment turns the plate geometry and the stage calibration into motor
positions. It never moves a motor: it gives the numbers, you type them in the beamline control.

**1 · Mark the samples on a photo of the plate.** Open a phone photo of the plate, click the four corners of the
sample area and draw a box on each sample; devices are placed on a microscope photo of the substrate. Typing the
heights H finishes the plate.

![Samples on the plate](QuickAlignment/docs/images/guide/samples_tab.png)

**2 · Go to a sample.** The Stage & Optics tab lists, for every sample and device, the ST / SZ / SN that put it on the
beam in the analyzer focus at the start orientation (SRn 120°, SRz 0°), and the optic position (ZPS / CPS) for focus.
Once the first sample is found on the beam, **Fine tunings by ZPS/CPS** corrects the drawing (the whole plate in SZ, the sample
in ST / height): the other samples then come out right too.

![Stage & Optics tab](QuickAlignment/docs/images/guide/stage_tab.png)

**3 · Turn it without losing it.** Enter the wanted SRn / SRz: the Rotate sample tab gives the new ST / SZ that keep
the same point on the beam and the optic position that refocuses on it. After an SRz turn the point also slides along
the beam, away from the analyzer focus (2 mm at SRz −24°): the program says how far, and **Correct SN** gives the SN,
ST, SZ that put it back on the analyzer focus. Positions out of the motor ranges or where the plate would touch the
optic or the analyzer are refused. If the sample is then seen off the piezo centre on a map, one more step recentres
it.

![Turning the sample: new ST / SZ / SN and optic](QuickAlignment/docs/images/guide/rotate_tab.png)

**No time to prepare?** For a sample found on the beam with nothing prepared, the *Quick sample rotation* tab locates
it on the plate from the optic position in focus and gives the position after the rotation.

## Tested at the beamline

With the configuration of the capillary calibration of 2026-11-14, two rotations were checked with
SPEM maps (300 × 300 µm, 10 µm steps) before and after the turn (beamline report of 2026-11-14):

| sample | rotation | stage moved | sample found from the prediction | focus |
|---|---|---|---|---|
| device D1 (gating plate) | SRn 120 → 150, SRz 0 → −10, SN corrected | 0.15 mm ST, 0.09 mm SZ, 0.15 mm SN | **22 µm** | capillary not touched, same spectra |
| graphene Cav | SRz 0 → −26.9, SN corrected | 0.94 mm ST, 1.95 mm SN | **27 µm** | capillary not touched, same spectra |

![Device D1: the same electrodes on the map before and after the rotation](docs/images/spem_compare.png)

![Cav before and after SRz −26.9°: same place, same spectrum](docs/images/cav_compare.png)

- **Found within 50 µm.** Once the first sample is found and corrected, the predicted positions are within 50 µm:
  22 and 27 µm after the rotations above, ≤ 34 µm at the calibration check points predicted before they were
  measured. The sample is on the first SPEM map at the new position; no search is needed. From the photo alone, the
  first sample is found within ~0.1 mm (D1: 0.10 mm in x and y on a blurred photo).
- **Not lost by the rotation.** The stage moved by up to 2 mm and the plate turned by 27°; the sample stayed on the
  beam, on the same map. On 2026-10-24 (user guide example) a turn of SRn −28° / SRz −24° was found within
  8 µm in ST and 12 µm in SZ.
- **Focus corrected automatically.** With *Correct SN* the point is put back on the analyzer focus, so the optic
  stays where it was (CPS 61.38 before and after the Cav turn, same spectral shape). With SN kept, the program gives
  the optic position instead: ZPS 54.30 predicted, 54.33 found (zone plate, SRn 140 / SRz −15, beamline report of
  2026-11-15).

**Photon energy.** The configurations were measured at 95 eV, and "the working distance of the optic is fixed" holds
at that energy. At another photon energy the optic positions are shifted (zone plate: focal length ∝ hv; capillary:
achromatic), from `configs/optics_vs_hv.json`, where foci measured at other energies are added as they are tested
(*Photon energy* field of the Stage & Optics tab; agent tools `align_photon_energy`, `align_add_optic_hv_point`).

The positions are as good as the stage calibration in `configs/`, made by the beamline staff with
RealSampleCalibration ([staff guide](RealSampleCalibration/docs/pdf/RealSampleCalibration_staff_guide_en.pdf)).
If *Fine tunings by ZPS/CPS* moves a sample by more than 0.3 mm, or all samples the same way, ask the staff to recalibrate.

## AI assistant (optional)

The same computations are available to an AI assistant (Claude or any MCP client) through the MCP server in
[`Agent/`](Agent/): it can read plate photos, keep track of what was measured and guide a calibration. It is not
needed: everything above is done in the QuickAlignment window. The only feature without a window is the
Brillouin-zone helper (SRn / SRz that bring K or M to the slit centre). Set-up and tools:
[Agent/README.md](Agent/README.md).

## Start

```bash
pip install -r requirements.txt
```

Then double-click `QuickAlignment/QuickAlignment.py` or `RealSampleCalibration/RealSampleCalibration.py` (on Windows
the `.pyw` files open without a console).

## Repository

```
QuickAlignment/          program, user guide, technical README
RealSampleCalibration/   program, staff guide, protocol, calculation details
Agent/                   MCP server for AI assistants
configs/                 calibration configurations (newest per optic is used)
docs/                    correction buttons, figures
src/quickalignment/      shared code (core, alignment, realsample, optics, ui, agent)
```

This repository holds the programs and their documentation. Their development (tests, reports and memos, tools)
is kept in a separate repository.
