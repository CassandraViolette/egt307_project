# Data

## Source
**BD3: Building Defects Detection Dataset**
P. Kottari and P. Arjunan, 2024. Indian Institute of Science.
- Kaggle: https://www.kaggle.com/datasets/praveenkottari/bd3-dataset-for-building-defect-detection
- Paper: https://doi.org/10.1145/3671127.3698789

Smartphone photos of building walls taken about 1 m away, from 50+ buildings
aged 10–60 years, indoors and outdoors.

## Licence
Not specified on Kaggle. Used for educational purposes only, with credit to the
authors. The full dataset is not redistributed in this repository.

## Classes
| Class | Meaning | Images |
|---|---|---|
| algae | Green, brown or black patches on the surface | 620 |
| major_crack | Crack with a visible gap | 580 |
| minor_crack | Crack without a visible gap | 624 |
| peeling | Paint coming off | 520 |
| plain | Wall with no defect | 600 |
| spalling | Surface broken off, inner material exposed | 500 |
| stain | Colour marks on the surface | 521 |

## Folders
- `sample/` — 5 images per class, committed for quick testing and demos
- `raw/` — full dataset, **not committed** (in `.gitignore`)

## How to get the full dataset
1. Download the dataset from the Kaggle link above
2. Unzip so the class folders sit directly inside `data/raw/`
   (e.g. `data/raw/algae/`, `data/raw/spalling/`)