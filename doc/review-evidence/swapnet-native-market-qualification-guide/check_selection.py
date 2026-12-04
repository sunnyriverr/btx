"""Print the documented runner selection without importing or launching tests."""
import ast
from pathlib import Path
import re
import shlex
import sys

runner_path, guide_path = map(Path, sys.argv[1:])
tree = ast.parse(runner_path.read_text(), filename=str(runner_path))
script_lists = {}
framework = next(assignment.value for assignment in tree.body
                 if isinstance(assignment, ast.Assign) and
                 any(isinstance(target, ast.Name) and target.id == 'TEST_FRAMEWORK_UNIT_TESTS'
                     for target in assignment.targets))
framework_name = ast.literal_eval(framework)
for assignment in tree.body:
    if not isinstance(assignment, ast.Assign) or len(assignment.targets) != 1:
        continue
    target = assignment.targets[0]
    if isinstance(target, ast.Name) and target.id in {'EXTENDED_SCRIPTS', 'BASE_SCRIPTS', 'BTX_BASE_SCRIPTS'}:
        script_lists[target.id] = [
            framework_name if isinstance(item, ast.Name) and item.id == 'TEST_FRAMEWORK_UNIT_TESTS'
            else ast.literal_eval(item) for item in assignment.value.elts
        ]
assert len(script_lists) == 3

selector, = [node for node in ast.walk(tree) if
             isinstance(node, ast.For) and isinstance(node.target, ast.Name) and
             node.target.id == 'test' and isinstance(node.iter, ast.Name) and node.iter.id == 'tests']
selector_source = ast.get_source_segment(runner_path.read_text(), selector)
assert 'matching_scripts = [s for s in ALL_SCRIPTS if s.startswith(script)]' in selector_source
command, = re.findall(r'`(build/test/functional/test_runner[.]py [^`]+)`', guide_path.read_text())
tests = shlex.split(command)[1:]
assert all(re.fullmatch(r'[a-z0-9_]+[.]py', item) for item in tests)
# Execute only the pinned runner's isolated explicit-name selection loop.
catalog = list(dict.fromkeys(sum(script_lists.values(), [])))
context = {'tests': tests, 'ALL_SCRIPTS': catalog, 'test_list': [], 'BOLD': ('', '')}
exec(compile(ast.Module(body=[selector], type_ignores=[]), str(runner_path), 'exec'), context)
selected = context['test_list']
print('Documented explicit selection:')
for item in selected:
    print(f'  {item}')
market = 'feature_swapnet_market.py --descriptors'
expected = ['feature_swapnet.py', market, 'rpc_swapnet_principal.py --descriptors',
            'p2p_swapnet_frames.py', 'wallet_swapnet_relock.py --descriptors']
assert market not in script_lists['BTX_BASE_SCRIPTS']
print('Default BTX list contains market variant: no')
unchanged = [item for item in selected if item != market]
assert unchanged == [item for item in expected if item != market], unchanged
assert len(set(selected)) == len(selected), selected
print('Four earlier variants unchanged, no repeated variants')
if selected != expected:
    print('FAIL: documented list omits the registered market test')
    raise SystemExit(1)
print('PASS: documented list resolves to the five registered SwapNet variants')
