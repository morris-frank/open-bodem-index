#!/usr/bin/env python3

import json
from pathlib import Path

import pandas as pd
import pyreadr


def convert_rda_folder(folder: str) -> None:
    folder_path = Path(folder)

    for rda_path in folder_path.glob("*.rda"):
        print(f"Processing: {rda_path.name}")

        result = pyreadr.read_r(rda_path)

        if not result:
            print(f"  No objects found")
            continue

        for obj_name, obj in result.items():
            if not isinstance(obj, pd.DataFrame):
                print(f"  Skipped non-DataFrame object: {obj_name}")
                continue

            if len(result) == 1:
                base = rda_path.with_suffix("")
            else:
                base = rda_path.with_name(f"{rda_path.stem}_{obj_name}")

            csv_path = base.with_name(base.name + ".csv")
            json_path = base.with_name(base.name + "_schema.json")

            # Save CSV
            obj.to_csv(csv_path, index=False)

            # Build schema
            schema = {"columns": [{"name": col, "dtype": str(obj[col].dtype)} for col in obj.columns]}

            # Save JSON schema
            with open(json_path, "w") as f:
                json.dump(schema, f, indent=2)

            print(f"  Saved: {csv_path.name}")
            print(f"  Saved: {json_path.name}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python convert_rda.py <folder_path>")
        sys.exit(1)

    convert_rda_folder(sys.argv[1])
