"""Build just the normal hello-scheduling test from the maintained C++ file."""
from pathlib import Path
import subprocess

work = Path(__file__).resolve().parent
source = work / 'source' / 'src'
maintained = (source / 'swapnet' / 'test_transport.cpp').read_text()
start = maintained.index('static void test_hello_reminders_until_peer_progress()')
case = maintained[start:maintained.index('int main()', start)]
entry = work / 'hello-reminder-fixture.cpp'
entry.write_text('#include <swapnet/transport.h>\n#include <cassert>\n'
                 '#include <iostream>\nusing namespace swapnet;\n' + case +
                 '\nint main() { test_hello_reminders_until_peer_progress(); '
                 'std::cout << "Hello reminder fixture passed\\n"; }\n')
output = work / 'hello-reminder-fixture'
subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O0', '-I', source, entry,
                source / 'swapnet/transport.cpp', '-o', output], check=True)
subprocess.run([output], check=True)
