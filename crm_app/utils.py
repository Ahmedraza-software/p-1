import csv
from io import TextIOWrapper
from django.db import transaction
from .models import CustomUser, Record

@transaction.atomic
def handle_csv_stream(stream):
    # stream is a file-like text stream (decoded)
    reader = csv.DictReader(stream)
    stats = {
        'rows_processed': 0,
        'rows_created': 0,
        'rows_skipped_no_user': 0,
        'verifier_sums': {},
        'bpo_sums': {},
        'user_sums': {},
    }

    for row in reader:
        stats['rows_processed'] += 1
        username = row.get('username') or row.get('user')
        if not username:
            stats['rows_skipped_no_user'] += 1
            continue
        try:
            user = CustomUser.objects.get(username=username)
        except CustomUser.DoesNotExist:
            stats['rows_skipped_no_user'] += 1
            continue

        try:
            sold = int(row.get('sold_number', 0) or 0)
        except ValueError:
            sold = 0

        verifier = (row.get('verifier') or '').strip()
        bpo = (row.get('bpo') or '').strip()

        extra = {k: v for k, v in row.items() if k not in ['username','verifier','bpo','sold_number']}

        Record.objects.create(
            user=user,
            username=username,
            verifier=verifier,
            bpo=bpo,
            sold_number=sold,
            extra_data=extra
        )
        stats['rows_created'] += 1

        stats['verifier_sums'][verifier] = stats['verifier_sums'].get(verifier, 0) + sold
        stats['bpo_sums'][bpo] = stats['bpo_sums'].get(bpo, 0) + sold
        stats['user_sums'][username] = stats['user_sums'].get(username, 0) + sold

    def top_from_dict(d):
        if not d:
            return None, 0
        k = max(d, key=lambda x: d[x])
        return k, d[k]

    stats['top_verifier'] = top_from_dict(stats['verifier_sums'])
    stats['top_bpo'] = top_from_dict(stats['bpo_sums'])
    stats['top_user'] = top_from_dict(stats['user_sums'])

    return stats
