"""Opt-in ADS retrieval using a request exported from the official dataset form."""
import argparse
import json
import os
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request', type=Path, help='JSON request exported from ADS dataset form')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    request = json.loads(args.request.read_text())
    if not isinstance(request, dict) or not request:
        parser.error('Expected a nonempty request object')
    if args.output.exists():
        parser.error('Output already exists')
    token = os.environ.get('ADS_API_TOKEN')
    if not token:
        parser.error('Set ADS_API_TOKEN privately; accept dataset licence on ADS first')
    import cdsapi
    args.output.parent.mkdir(parents=True, exist_ok=True)
    client = cdsapi.Client(url='https://ads.atmosphere.copernicus.eu/api', key=token, quiet=True)
    client.retrieve('cams-global-reanalysis-eac4', request, str(args.output))


if __name__ == '__main__':
    main()
