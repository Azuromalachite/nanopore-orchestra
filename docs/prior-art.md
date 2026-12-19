# Prior art and the open question

## ORCH-LIT01 · Search record

Reviewed 19 December 2026. This is a targeted public-source review. Searches covered indexed papers and preprints, Google Patents, GitHub, iGEM and artist documentation. Representative search strings included “nanopore” with “audification”, “music”, “squiggle space” + “UW”, “target squiggle”, “raw signal shapes”, and “without basecalling” + “DNA data storage”. A second pass followed the UW demonstration into the patent family and related barcode work.

We looked for a declared audio waveform chosen before DNA design, measured current from the resulting molecule and playback using a fixed signal transformation without calling bases. Live playback is an additional claim requiring evidence about latency. No reviewed source documented all three core conditions. Unindexed performances, unpublished work and descriptions in other terminology could change this assessment.

## ORCH-LIT02 · Music and sonification

| Source | Evidence | What remains unclear |
| --- | --- | --- |
| [Eccles, 2016 poster](https://doi.org/10.7490/f1000research.1112810.1) · [methods](https://device.report/m/72cf63b87de0ec8625a6ce55be65fb36d57459c302973e34181c865e58729b03) | A tomato DNA recording controlled the frequency of a carrier after smoothing and transformation. | Continuous live playback and a preselected acoustic target were not established. |
| [Alex May, Sequence Music, 2016](https://alexmayarts.co.uk/works/sequence-music/) | Gallery sequencing supplied a generative music system in Fugio. | The artist does not specify whether it consumed raw current. |
| [Lee et al., 2020](https://doi.org/10.1038/s41467-020-18681-5) and [Biosystems, 2024](https://doi.org/10.1016/j.biosystems.2024.105136) | Musical events such as pitch and duration are represented symbolically. | A score can survive even when the physical waveform differs entirely. |

## ORCH-LIT03 · Intentional current shapes

The most relevant result is [Doroschak et al., 2020, Fig. 2b](https://pmc.ncbi.nlm.nih.gov/articles/PMC7642340/#Fig2). The authors designed DNA to draw UW in the current trace and compared simulation with a MinION measurement. This establishes intentional shape design. A recognizable outline can tolerate local stretching that would change pitch or rhythm.

[Concatenated nanopore DNA codes](https://research.monash.edu/en/publications/concatenated-nanopore-dna-codes/), [SUSTag, 2025](https://doi.org/10.1038/s41467-025-64293-2) and [constrained coding, 2025](https://doi.org/10.1038/s41598-025-08531-z) address distinguishability or data recovery. A classifier may correctly identify two traces despite large acoustic differences.

## ORCH-LIT04 · Patent records

| Public documents | Relevant disclosure |
| --- | --- |
| [US20200370111A1](https://patents.google.com/patent/US20200370111A1/en) and [US20240060125A1](https://patents.google.com/patent/US20240060125A1/en) | Molecular tagging, including the simulated and experimental UW traces in Fig. 2. Count these related disclosures together. |
| [US20230419331A1](https://patents.google.com/patent/US20230419331A1/en) and [WO2022073063A1](https://patents.google.com/patent/WO2022073063A1/en) | Oligonucleotides representing digital information and decoding from electrical signals. |

This register summarizes disclosures only. It does not determine patent validity, enforceability or freedom to operate.

## ORCH-LIT05 · Claim boundary

The open question is whether a chosen sound survives the measurement clock with sufficient fidelity for listeners to recognize it. A fair test would declare the reference audio and playback transform in advance, keep the target unavailable to the player, compare unrelated traces and report repeated measurements. Report performance in physical time separately from any time-aligned score. A lookup table triggering a stored sample would test identification instead.
