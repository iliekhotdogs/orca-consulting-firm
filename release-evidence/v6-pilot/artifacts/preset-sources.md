# Interval timer preset sources (FB-02, AC-03)

Scope: the two default presets in the brief (`BRIEF.md`, Decisions recorded after Gauge plan check). Both primary studies were checked through their PubMed or PMC abstract records, retrieved 2026-12-03 via NCBI E-utilities. Full texts were not available to this check, so protocol details below come from the abstracts only.

## Presets

| Name | Work (s) | Rest (s) | Rounds | Source |
| :--- | :--- | :--- | :--- | :--- |
| Tabata (default) | 20 | 10 | 8 | Tabata I, et al. Med Sci Sports Exerc. 1996;28(10):1327-30. https://pubmed.ncbi.nlm.nih.gov/8897392/ |
| Long intervals | 60 | 75 | 8 | Little JP, et al. J Physiol. 2010;588(Pt 6):1011-1022. https://pmc.ncbi.nlm.nih.gov/articles/PMC2849965/ |

## Study 1: Tabata et al. (1996), PubMed 8897392

- Studied: two experiments on a mechanically braked cycle ergometer. Experiment 1 tested 6 weeks of moderate endurance training. Experiment 2 tested high-intensity intermittent training in seven subjects, 5 days a week for 6 weeks.
- Protocol quoted from abstract: "seven to eight sets of 20-s exercise at an intensity of about 170% of VO2max with a 10-s rest between each bout."
- Trace to preset:
  - Work 20 s = "20-s exercise" bout.
  - Rest 10 s = "10-s rest between each bout."
  - Rounds 8 = upper half of the "seven to eight sets" range. The preset uses 8, which is within the reported range.
- Adaptations:
  - The timer encodes timing only. The study's intensity (about 170% VO2max) is not encoded and cannot be, since the timer has no intensity input.
  - "Sets" in the study is mapped to "rounds" in the timer.
  - The timer starts with Work and ends after the last Work interval. The abstract does not say whether a rest followed the final set. The timer does not add a trailing rest, per the brief's decision.
  - Study subjects and training schedule (6 weeks, 5 days a week) are not part of the preset.

## Study 2: Little et al. (2010), PMC2849965

- Studied: a low-volume high-intensity interval training model. Seven men trained six sessions over 2 weeks on a cycle ergometer.
- Protocol quoted from abstract: "8–12 × 60 s intervals at ∼100% of peak power output elicited during a ramp peak test (355 ± 10 W) separated by 75 s of recovery."
- Trace to preset:
  - Work 60 s = "60 s intervals."
  - Rest 75 s = "separated by 75 s of recovery."
  - Rounds 8 = lower bound of the "8–12" range. The preset uses 8, which is within the reported range.
- Adaptations:
  - Intensity (about 100% of peak power output, set from a ramp test) is not encoded. The timer has no power or heart-rate input.
  - "Recovery" in the study is mapped to "rest" in the timer. The abstract does not state the intensity of the recovery period.
  - The study's 6-session, 2-week program is reduced to one session's interval timing.
  - Round count 8 is the low end of the study's range, not the study's midpoint or maximum.

## Timer behavior the presets rely on

- Phases: work, then rest between rounds. The Rest phase follows each round except the last, so the session ends on the last Work interval.
- The state exposes `phase`, one-based `round`, and `remainingMs`, per the brief's shared timer interface.
- Both presets use whole seconds and round counts within the brief's limits (work 1–3600 s, rest 0–3600 s, rounds 1–999).

## Not confirmed

- Full texts were not read. Warm-up, cool-down, the exact number of sets per session, and the ending rule for each study were not verified from the primary text. The Tabata full text is not open access in the PubMed record. The Little PMC record returned abstract text only through efetch.
- Tabata's "seven to eight sets" is taken from the abstract wording. Whether all subjects completed eight sets was not confirmed.
- Intensity is the main difference between each study and its preset. Neither preset is an intensity prescription.
