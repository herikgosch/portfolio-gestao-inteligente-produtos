import json
from pathlib import Path
from .core import analyze, transitions


def main():
    data = json.loads((Path(__file__).resolve().parent.parent / 'examples/scenario.json').read_text(encoding='utf-8'))
    previous, current = data['previous'], data['current']
    report = analyze(current)
    report['history'] = transitions(previous, current, data['observed_on'])
    print(json.dumps(report, ensure_ascii=False, indent=2, default=str))


if __name__ == '__main__':
    main()
