"""Release builder. Include only named runtime files, never local results."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root=Path(__file__).resolve().parents[1]
skill=root/'skills/travel-zine'
paths=['SKILL.md','agents/openai.yaml','assets/theme.json','references/editorial.md',
       'references/production.md','scripts/fonts.py','scripts/layout.py','scripts/photos.py',
       'scripts/zine.py','scripts/requirements.txt']
with ZipFile(root/'travel-zine.zip','x',ZIP_DEFLATED) as target:
    for name in paths:
        path=skill/name
        if path.resolve()!=path or not path.is_file():
            raise ValueError(name)
        target.write(path,'travel-zine/'+name)
    if (root/'LICENSE').is_file():
        target.write(root/'LICENSE','travel-zine/LICENSE')
