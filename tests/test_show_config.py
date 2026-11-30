import sys

import yaml
from omegaconf import OmegaConf

from rag.index import load_cfg


def test_prints_config_with_exp_inheritance_applied(monkeypatch, capsys):
    from rag.show_config import main

    monkeypatch.setattr(sys, "argv", ["show_config", "+exp=current"])
    main()
    printed = yaml.safe_load(capsys.readouterr().out)
    assert printed == OmegaConf.to_container(load_cfg(["+exp=current"]))
    assert printed != OmegaConf.to_container(load_cfg())
