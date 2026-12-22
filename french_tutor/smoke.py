from pathlib import Path

from flask import current_app

from french_tutor.smoketest import require, smoke_test


@smoke_test
def static_files_present():
    index = Path(current_app.static_folder) / 'index.html'
    require(index.is_file(), f'{index} is missing')
