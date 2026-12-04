"""Local checks available without an Android SDK; not an APK build or API integration test."""
from pathlib import Path
import hashlib
import json
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/verification'
CACHE = Path.home() / '.gradle/caches/modules-2/files-2.1'
JAVA = Path.home() / '.jdks/jdk-17.0.20.1+1/bin/java.exe'
GRADLE = Path.home() / '.gradle/wrapper/dists/gradle-9.1.0-bin/9agqghryom9wkf8r80qlhnts3/gradle-9.1.0/lib'

def jar(folder):
    return str(next((CACHE / folder).rglob('*.jar')))

def run(args):
    result = subprocess.run([str(x) for x in args], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
    print(result.stdout, end='', flush=True)
    if result.returncode:
        print(result.stderr, flush=True)
        raise RuntimeError(f'Check failed: {args[0]} (exit {result.returncode})')
    return result.stdout

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    count = 0
    for module in ('app', 'core', 'wear', 'aa'):
        for file in (ROOT / module / 'src/main/res').rglob('*.xml'):
            ET.parse(file); count += 1
        run([OUT / 'aapt2.exe', 'compile', '--dir', ROOT / module / 'src/main/res', '-o', OUT / f'{module}-verified.zip'])
        print(f'{module}: Android resource compilation passed', flush=True)
    compiler_cp = ';'.join([jar('org.jetbrains.kotlin/kotlin-compiler-embeddable/2.2.10'), str(GRADLE / '*'), str(GRADLE / 'plugins/*')])
    baseline = {f['path']: f['sha'] for f in json.loads((ROOT / 'tools/source-text-manifest.json').read_text())['files']}
    changed = []
    for module in ('app', 'core', 'wear'):
        for file in (ROOT / module / 'src').rglob('*.kt'):
            data = file.read_bytes()
            blob = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
            if baseline.get(file.relative_to(ROOT).as_posix()) != blob:
                changed.append(file)
    syntax = run([JAVA, '-Djava.awt.headless=true', '-cp', compiler_cp, OUT / 'ParseKotlin.java', *changed])
    # Only SystemClock is stubbed. Every test passes an explicit monotonic time; calling the stub fails.
    clock = OUT / 'SystemClock.kt'
    clock.write_text('package android.os\nobject SystemClock { @JvmStatic fun elapsedRealtime(): Long = error("Pass explicit time in local tests") }\n')
    stdlib = jar('org.jetbrains.kotlin/kotlin-stdlib/2.2.10')
    junit = jar('junit/junit/4.13.2')
    hamcrest = jar('org.hamcrest/hamcrest-core/1.3')
    test_cp = ';'.join([stdlib, junit, hamcrest])
    test_jar = OUT / 'otp-policy-tests.jar'
    run([JAVA, '-cp', compiler_cp, 'org.jetbrains.kotlin.cli.jvm.K2JVMCompiler', '-no-stdlib', '-no-reflect',
         '-jvm-target', '17', '-classpath', test_cp, '-d', test_jar,
         ROOT / 'core/src/main/java/com/openzeekr/app/net/EmailOtp.kt',
         ROOT / 'core/src/test/java/com/openzeekr/app/net/EmailOtpTest.kt', clock])
    tests = run([JAVA, '-cp', str(test_jar) + ';' + test_cp, 'org.junit.runner.JUnitCore', 'com.openzeekr.app.net.EmailOtpTest'])
    report = {'xml_parsed': count, 'resource_compilation': ['app', 'core', 'wear', 'aa'],
              'kotlin_syntax': syntax.strip(), 'otp_policy_tests': tests.strip(),
              'apk_built': False, 'live_otp_tested': False,
              'limitations': 'Syntax checks do not resolve Compose/Android APIs. OTP policy tests stub SystemClock and use explicit times. No live Zeekr request was made.'}
    (OUT / 'verification-result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')

if __name__ == '__main__':
    main()
