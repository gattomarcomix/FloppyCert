"""Select a single step log from an authenticated run-attempt ZIP archive.

Archive provenance and the GitHub archive naming convention must be verified
by the caller. This is not a signature or an authenticated archive transport.
"""
import io
import zipfile
from fc_dispatch_job_evidence import JOBS, STEP
from fc_dispatch_log_evidence import MAX_LOG

MAX_ARCHIVE = 64 * 1024 * 1024
MAX_ENTRIES = 10000


def extract_step_log(raw, *, gate, job, archive_authenticated=False):
    if archive_authenticated is not True:
        raise ValueError("STEP_LOG_AUTHORITY")
    if type(raw) is not bytes or len(raw) > MAX_ARCHIVE:
        raise ValueError("STEP_LOG_ARCHIVE_SIZE")
    if gate not in JOBS or job.get("name") != JOBS[gate]:
        raise ValueError("STEP_LOG_JOB")
    steps = job.get("steps")
    if type(steps) is not list or any(type(s) is not dict for s in steps):
        raise ValueError("STEP_LOG_STEPS")
    numbers = [s.get("number") for s in steps]
    if any(type(n) is not int or n < 1 for n in numbers) or len(set(numbers)) != len(numbers):
        raise ValueError("STEP_LOG_NUMBER")
    selected = [s for s in steps if s.get("name") == STEP]
    if len(selected) != 1:
        raise ValueError("STEP_LOG_AMBIGUOUS")
    step = selected[0]
    if step.get("status") != "completed" or step.get("conclusion") != "success":
        raise ValueError("STEP_LOG_UNVERIFIED")
    expected = JOBS[gate]+"/"+str(step["number"])+"_"+STEP+".txt"
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        if len(entries) > MAX_ENTRIES:
            raise ValueError("STEP_LOG_ENTRIES")
        names = [entry.filename for entry in entries]
        if len(set(names)) != len(names):
            raise ValueError("STEP_LOG_DUPLICATE_ENTRY")
        matches = [entry for entry in entries if entry.filename == expected]
        if len(matches) != 1:
            raise ValueError("STEP_LOG_MISSING")
        entry = matches[0]
        if entry.is_dir() or entry.file_size > MAX_LOG or entry.flag_bits & 1:
            raise ValueError("STEP_LOG_ENTRY")
        with archive.open(entry) as stream:
            data = stream.read(MAX_LOG+1)
        if len(data) != entry.file_size or len(data) > MAX_LOG:
            raise ValueError("STEP_LOG_SIZE")
        return data
