from pathlib import Path
import shutil,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else r"D:\Big data project")
s=(root/'src/phase3.py').read_text(encoding='utf8')
Path('legacy.py').write_text('# CloudMind phase3.py, inference only\nimport re,json,math\nfrom pathlib import Path\n'+s[s.index('def _murmur'):s.index('def predict_sentiment')],encoding='utf8')
state=max((root/'data/processed/phase3').glob('*/pipeline/text_classifier_state.json'),key=lambda f:f.stat().st_mtime)
print(state)
shutil.copyfile(state,'text_classifier_state.json')
