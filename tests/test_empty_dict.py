from collections import OrderedDict

import pytest
import pyexcel as p


@pytest.mark.parametrize("adict", [{}, OrderedDict()])
def test_empty_dict_gives_an_empty_sheet(adict):
    assert p.get_array(adict=adict) == []
    assert p.get_sheet(adict=adict).to_array() == []
