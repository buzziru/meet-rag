"""override를 적용해 상속을 모두 푼 최종 설정을 YAML로 출력한다.

실험 config는 기준 EXP를 차례로 상속해 최종 값을 파일만 보고 알기 어렵다
(`configs/exp/current.yaml`). 보간(`${...}`)은 그대로 둔다. 경로 템플릿 일부가 설정에 따라 없는
키(예: `rewriter.name`)를 가리켜 모두 resolve하면 실패한다.
예: `uv run python -m rag.show_config +exp=current`
"""

import sys

from omegaconf import OmegaConf

from rag.index import load_cfg


def main() -> None:
    print(OmegaConf.to_yaml(load_cfg(sys.argv[1:])), end="")


if __name__ == "__main__":
    main()
