import os

# NumPy would set aside about 350 MB for threads we do not need. It must be told before anything loads it.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
