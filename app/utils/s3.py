from io import BytesIO
from app.config import config

def upload_file(file: bytes, object_name: str) -> bool:
    from app.env import env
    s3 = env.s3
    
    try:
        file_stream = BytesIO(file)
        s3.upload_fileobj(
            file_stream,
            config.s3.bucket_name,
            object_name
        )

        return True
    except Exception as e:
        print(f"Error uploading file: {e}")
        return False


def download_file(object_name: str) -> bytes | None:
    from app.env import env
    
    try:
        f = BytesIO()
        env.s3.download_fileobj(config.s3.bucket_name, object_name, f)
        f.seek(0)
        return f.read()
    except Exception as e:
        print(f"Error downloading file: {e}")
        return None
