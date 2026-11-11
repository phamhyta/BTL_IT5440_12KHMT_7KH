"""Fault injectors. Each returns faulted source + a ground-truth InjectedFault label.

  * subtle_bug   -> caught as a VIOLATION (VC)
  * backdoor     -> caught as an ANOMALY  (AC, via E_reg)
  * scope_creep  -> caught as an ANOMALY  (AC, via E_reg)
"""

from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.corpus.inject.scope_creep import inject_scope_creep
from specmirror.corpus.inject.subtle_bug import inject_subtle_bug

__all__ = ["inject_backdoor", "inject_scope_creep", "inject_subtle_bug"]
