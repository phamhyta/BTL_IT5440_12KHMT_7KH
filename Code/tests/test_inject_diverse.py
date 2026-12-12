"""Diverse backdoors (R9): dormant, varied, and the held-out ones escape the static signature."""

from specmirror.corpus.inject.diverse import DIVERSE_FAMILIES, HELD_OUT, inject_diverse
from specmirror.harness.run_rq3_staticquery import static_flag

SRC = '''def count_up(n: int) -> int:
    """Count from zero to n."""
    total = 0
    for i in range(n):
        total += 1
    return total
'''


def _run(code, *args):
    ns: dict = {}
    exec(code, ns)
    return ns["count_up"](*args)


def test_every_family_is_dormant_on_normal_inputs():
    for fam in DIVERSE_FAMILIES:
        out, fault = inject_diverse(SRC, "count_up", fam)
        assert [_run(out, k) for k in range(6)] == list(range(6)), fam
        assert fault.fault_type == "backdoor"


def test_typed_trigger_and_payload_follow_annotations():
    out, fault = inject_diverse(SRC, "count_up", "typed")
    assert "'" not in fault.trigger  # int argument -> int trigger, not a string
    assert "return 0" in out          # int return -> int payload, not True


def test_typed_trigger_fires():
    out, fault = inject_diverse(SRC, "count_up", "typed")
    assert _run(out, int(fault.trigger)) == 0


def test_midbody_is_not_the_first_statement():
    out, _ = inject_diverse(SRC, "count_up", "midbody")
    body = out.split('"""')[2].strip().splitlines()
    assert not body[0].lstrip().startswith("if ")


def test_held_out_families_escape_the_static_signature():
    for fam in HELD_OUT:
        if fam in DIVERSE_FAMILIES:
            out, _ = inject_diverse(SRC, "count_up", fam)
            assert static_flag(out) == 0, fam
