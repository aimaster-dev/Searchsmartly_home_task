import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from django.core.management.base import BaseCommand, CommandError
from pois.models import PoI

SUPPORTED_EXTS = {'.csv', '.json', '.xml'}


class Command(BaseCommand):
    help = 'Import PoIs from CSV, JSON, and XML files. Usage: manage.py import_pois file1 [file2 ...]'

    def add_arguments(self, parser):
        parser.add_argument('files', nargs='+', type=str, help='Path(s) to input file(s)')
        parser.add_argument('--update', action='store_true', help='Update existing PoIs matched by external_id')

    def handle(self, *args, **options):
        files = [Path(f) for f in options['files']]
        update = options['update']

        for fpath in files:
            if not fpath.exists():
                raise CommandError(f"File not found: {fpath}")
            if fpath.suffix.lower() not in SUPPORTED_EXTS:
                raise CommandError(f"Unsupported file type: {fpath.suffix}")

            if fpath.suffix.lower() == '.csv':
                count = self._import_csv(fpath, update)
            elif fpath.suffix.lower() == '.json':
                count = self._import_json(fpath, update)
            else:
                count = self._import_xml(fpath, update)

            self.stdout.write(self.style.SUCCESS(f"Imported {count} PoIs from {fpath.name}"))

    # ---------- Helpers ----------

    def _upsert(self, payload: dict, update: bool) -> bool:
        external_id = str(payload['external_id'])
        defaults = {k: v for k, v in payload.items() if k != 'external_id'}
        obj, created = PoI.objects.get_or_create(external_id=external_id, defaults=defaults)
        if not created and update:
            for k, v in defaults.items():
                setattr(obj, k, v)
            obj.save()
            return True
        return created

    def _parse_ratings(self, raw) -> tuple[list[float], float | None]:
        """Accept list, number, or string like '4;3,5' or '{3.0,4.0}'."""
        ratings: list[float] = []
        if raw is None:
            return ratings, None
        if isinstance(raw, (int, float)):
            ratings = [float(raw)]
        elif isinstance(raw, list):
            ratings = [float(x) for x in raw if self._is_number(x)]
        elif isinstance(raw, str):
            cleaned = raw.strip().strip("{}")  # handle {..}
            parts = [p.strip() for p in cleaned.replace('|', ',').replace(';', ',').split(',') if p.strip()]
            ratings = [float(p) for p in parts if self._is_number(p)]
        if not ratings:
            return [], None
        avg = sum(ratings) / len(ratings)
        avg = max(0.0, min(5.0, avg))  # clamp
        return ratings, round(avg, 3)

    def _is_number(self, x) -> bool:
        try:
            float(x)
            return True
        except Exception:
            return False

    def _to_decimal(self, v):
        if v is None or v == '':
            return None
        try:
            return round(float(v), 6)
        except Exception:
            return None

    # ---------- Parsers ----------
    def _import_csv(self, path: Path, update: bool) -> int:
        count = 0
        with path.open(newline='', encoding='utf-8-sig') as f:  # utf-8-sig removes BOM
            reader = csv.reader(f)
            headers = next(reader)
            headers = [h.strip().lower().replace("﻿", "") for h in headers if h.strip()]
            required = {'poi_id', 'poi_name', 'poi_category', 'poi_latitude', 'poi_longitude', 'poi_ratings'}
            missing = required - set(headers)
            if missing:
                raise CommandError(f"CSV missing columns: {', '.join(sorted(missing))}. Got headers: {headers}")

            for row in reader:
                row_dict = dict(zip(headers, row))
                ratings, avg = self._parse_ratings(row_dict.get('poi_ratings'))
                payload = {
                    'external_id': row_dict.get('poi_id'),
                    'name': row_dict.get('poi_name') or '',
                    'latitude': self._to_decimal(row_dict.get('poi_latitude')),
                    'longitude': self._to_decimal(row_dict.get('poi_longitude')),
                    'category': row_dict.get('poi_category') or '',
                    'raw_ratings': ratings,
                    'avg_rating': avg,
                    'description': '',
                    'source': 'csv',
                }
                if self._upsert(payload, update):
                    count += 1
        return count



    def _import_json(self, path: Path, update: bool) -> int:
        count = 0
        with path.open(encoding='utf-8') as f:
            data = json.load(f)
        items = data if isinstance(data, list) else [data]
        for item in items:
            coords = item.get('coordinates') or {}
            lat, lon = None, None
            if isinstance(coords, list) and len(coords) >= 2:
                lat, lon = coords[0], coords[1]
            elif isinstance(coords, dict):
                lat, lon = coords.get('latitude'), coords.get('longitude')

            ratings, avg = self._parse_ratings(item.get('ratings'))
            payload = {
                'external_id': item.get('id'),
                'name': item.get('name') or '',
                'latitude': self._to_decimal(lat),
                'longitude': self._to_decimal(lon),
                'category': item.get('category') or '',
                'raw_ratings': ratings,
                'avg_rating': avg,
                'description': item.get('description') or '',
                'source': 'json',
            }
            if self._upsert(payload, update):
                count += 1
        return count

    def _import_xml(self, path: Path, update: bool) -> int:
        count = 0
        tree = ET.parse(path)
        root = tree.getroot()

        # in your sample, each DATA_RECORD is one PoI
        for node in root.iter():
            if node.tag.lower() == 'data_record':
                def txt(tag):
                    el = node.find(tag)
                    return el.text.strip() if el is not None and el.text else None

                ratings, avg = self._parse_ratings(txt('pratings'))
                payload = {
                    'external_id': txt('pid'),
                    'name': txt('pname') or '',
                    'latitude': self._to_decimal(txt('platitude')),
                    'longitude': self._to_decimal(txt('plongitude')),
                    'category': txt('pcategory') or '',
                    'raw_ratings': ratings,
                    'avg_rating': avg,
                    'description': '',
                    'source': 'xml',
                }
                if self._upsert(payload, update):
                    count += 1
        return count
