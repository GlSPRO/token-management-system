from pathlib import Path
content = '''
REPLACE_ME
'''
Path('tokens/templates/tokens/issuer_dashboard.html').write_text(content, encoding='utf-8')
