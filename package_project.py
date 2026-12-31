"""Build a local submission copy from an allowlist, excluding logs and caches."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json

files = """
README.md PLAN.md .gitignore requirements.txt models.ps1 start.ps1
engine.py assistant.py legacy.py legacy_import.py server.py index.html guide.json
evaluate.py verify.py test_http.py package_project.py
hotel_reviews_100k.csv text_classifier_state.json
cases1000.json cases100000.json metrics1000.json metrics100000.json dialogues.json
Rapport.pdf Rapport_NLP.pdf report_nlp.py interface.png soutenance.html
audit.py audit.json Defense.md
""".split()
for optional in ['interface.png','Defense.md','soutenance.html','audit.py','audit.json','publish.py','dashboard.png','Presentation.pdf','Slides.pdf','small.png']:
    if optional not in files and Path(optional).is_file():
        files.append(optional)

if __name__ == '__main__':
    for path in files:
        if not Path(path).stat().st_size:
            raise ValueError(path)
    for size in (1000,100000):
        cases = json.loads(Path(f'cases{size}.json').read_text())
        assert len(cases)==200
    assert len(json.loads(Path('dialogues.json').read_text()))==15
    output = Path('CloudMind-local.zip')
    with ZipFile(output,'w',ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path)
    with ZipFile(output) as archive:
        assert archive.testzip() is None
        print(output,len(archive.namelist()),output.stat().st_size)


