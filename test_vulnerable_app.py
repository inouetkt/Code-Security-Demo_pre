"""
vulnerable_app.py の脆弱性を検出するテストコード。
各テストは、ソースコードを静的解析して脆弱性パターンの存在を確認する。
"""
import ast
import re
import unittest

TARGET = "vulnerable_app.py"


def _read_source() -> str:
    with open(TARGET, "r") as f:
        return f.read()


def _parse_tree() -> ast.Module:
    return ast.parse(_read_source())


class TestSQLInjection(unittest.TestCase):
    def test_string_concat_in_query(self):
        """SQL文に文字列結合が使われている（パラメータ化されていない）"""
        src = _read_source()
        self.assertRegex(src, r"""['"]SELECT .+\+""", "SQL Injection: 文字列結合によるクエリ構築を検出")


class TestOSCommandInjection(unittest.TestCase):
    def test_os_popen_with_user_input(self):
        """os.popen にユーザ入力が結合されている"""
        src = _read_source()
        self.assertIn("os.popen(", src, "OS Command Injection: os.popen の使用を検出")


class TestPathTraversal(unittest.TestCase):
    def test_open_with_concat_path(self):
        """open() にユーザ入力が直接結合されている"""
        src = _read_source()
        self.assertRegex(src, r'open\(.+\+\s*filename', "Path Traversal: ファイルパスへの直接結合を検出")


class TestHardcodedSecrets(unittest.TestCase):
    def test_hardcoded_aws_key(self):
        src = _read_source()
        self.assertRegex(src, r'(?i)(aws_secret|api_token|db_password)\s*=\s*["\'].+["\']',
                         "Hardcoded Secrets: ソースコード内の秘密情報を検出")


class TestWeakCryptography(unittest.TestCase):
    def test_md5_usage(self):
        src = _read_source()
        self.assertIn("hashlib.md5(", src, "Weak Crypto: MD5 の使用を検出")


class TestXSS(unittest.TestCase):
    def test_unescaped_html_output(self):
        """HTMLレスポンスにユーザ入力がエスケープなしで結合されている"""
        src = _read_source()
        self.assertRegex(src, r'return\s+["\']<.+\+\s*q', "XSS: エスケープなしのHTML出力を検出")


class TestInsecureDeserialization(unittest.TestCase):
    def test_pickle_loads(self):
        src = _read_source()
        self.assertIn("pickle.loads(", src, "Insecure Deserialization: pickle.loads の使用を検出")


class TestSubprocessShellInjection(unittest.TestCase):
    def test_subprocess_shell_true(self):
        src = _read_source()
        self.assertIn("shell=True", src, "Shell Injection: subprocess の shell=True を検出")


if __name__ == "__main__":
    unittest.main()
