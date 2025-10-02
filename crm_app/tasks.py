from celery import shared_task
from django.core.files.storage import default_storage
from io import TextIOWrapper
from .utils import handle_csv_stream

@shared_task(bind=True)
def process_csv_file(self, path):
    # path is the storage path to the uploaded file (relative)
    try:
        with default_storage.open(path, 'rb') as f:
            wrapper = TextIOWrapper(f, encoding='utf-8')
            stats = handle_csv_stream(wrapper)
        # optionally delete file after processing
        try:
            default_storage.delete(path)
        except Exception:
            pass
        return stats
    except Exception as e:
        return {'error': str(e)}
