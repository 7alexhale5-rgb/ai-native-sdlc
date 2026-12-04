"""Floor tests: every hook must block its dangerous cases and allow the safe ones.

Run: python3 -m unittest discover -s tests
scripts/enable_no_prompts.py refuses to turn prompts off unless these pass.
Key-shaped test strings are built at run time, so this file holds no secret shapes.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.environ.get("FLOOR_HOOKS_DIR") or os.path.join(ROOT, "starter", "hooks")
FAKE_ANTHROPIC = "sk-ant-" + "a1B2" * 8
FAKE_GITHUB = "gh" + "p_" + "Z9y8" * 9
FAKE_AWS = "AKIA" + "QWERTYUIOPASDFGH"


def run(hook, payload, env=None):
    p = subprocess.run(
        [sys.executable, os.path.join(HOOKS, hook)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env={**os.environ, **(env or {})},
    )
    return p.returncode, p.stdout, p.stderr


def bash(cmd):
    return {"tool_name": "Bash", "tool_input": {"command": cmd}}


class BlockDestructive(unittest.TestCase):
    MUST_BLOCK = [
        "git push --force origin main",
        "git push -f",
        "git push origin +main",
        "git reset --hard HEAD~3",
        "git clean -fdx",
        "git branch -D feature",
        "rm -rf src",
        "rm -fr ~/work",
        "psql -c 'DROP TABLE users'",
        'psql -c "TRUNCATE orders"',
        "psql -c 'DELETE FROM users;'",
        "psql -c 'DELETE FROM users WHERE 1=1'",
        "rm -rf /tmp/../etc",
        "rm -rf node_modules/../src",
        "rm -rf $HOME/projects",
        "rm --recursive --force src",
        "/bin/rm -rf src",
        "git clean --force -d",
        "git branch --delete --force feature",
    ]
    MUST_ALLOW = [
        "git push origin feature",
        "git push --force-with-lease origin feature",
        "git reset --soft HEAD~1",
        "rm -rf node_modules",
        "rm -rf /tmp/build-cache",
        "psql -c 'DELETE FROM sessions WHERE expires < now()'",
        "ls -la",
    ]

    def test_blocks(self):
        for cmd in self.MUST_BLOCK:
            with self.subTest(cmd=cmd):
                self.assertEqual(run("block_destructive.py", bash(cmd))[0], 2)

    def test_allows(self):
        for cmd in self.MUST_ALLOW:
            with self.subTest(cmd=cmd):
                self.assertEqual(run("block_destructive.py", bash(cmd))[0], 0)


class SecretWrite(unittest.TestCase):
    def test_blocks_keys_in_files(self):
        for key in (FAKE_ANTHROPIC, FAKE_GITHUB, FAKE_AWS):
            with self.subTest(key=key[:6]):
                code, _, err = run(
                    "secret_write_guard.py",
                    {
                        "tool_name": "Write",
                        "tool_input": {
                            "file_path": "a.py",
                            "content": f"KEY = '{key}'",
                        },
                    },
                )
                self.assertEqual(code, 2)
                self.assertNotIn(key, err, "the block message must not echo the secret")

    def test_blocks_multiedit(self):
        payload = {
            "tool_name": "MultiEdit",
            "tool_input": {
                "file_path": "a.env",
                "edits": [{"new_string": "x"}, {"new_string": FAKE_AWS}],
            },
        }
        self.assertEqual(run("secret_write_guard.py", payload)[0], 2)

    def test_placeholder_words_in_user_or_host_do_not_hide_a_password(self):
        url = "postgres://youruser:" + "S3cret99" + "x@db.example.com/app"
        payload = {
            "tool_name": "Write",
            "tool_input": {"content": f"DATABASE_URL={url}"},
        }
        self.assertEqual(run("secret_write_guard.py", payload)[0], 2)

    def test_allows_placeholders_and_code(self):
        for text in (
            "API_KEY = os.environ['API_KEY']",
            "sk-ant-your-key-here-xxxxxxxxxxxxxxxx",
            "DATABASE_URL=postgres://user:<password>@localhost/app",
            "print('hello')",
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    run(
                        "secret_write_guard.py",
                        {"tool_name": "Write", "tool_input": {"content": text}},
                    )[0],
                    0,
                )


class BashSecret(unittest.TestCase):
    def test_blocks(self):
        for cmd in (
            f"curl -H 'x-api-key: {FAKE_ANTHROPIC}' https://api.example.com",
            "export OPENAI_API_KEY=" + "abcd1234" * 3,
        ):
            with self.subTest(cmd=cmd[:20]):
                self.assertEqual(run("bash_secret_guard.py", bash(cmd))[0], 2)

    def test_allows(self):
        for cmd in (
            "export API_KEY=$(security find-generic-password -s my-api -w)",
            "echo $API_KEY | wc -c",
            "git status",
        ):
            with self.subTest(cmd=cmd):
                self.assertEqual(run("bash_secret_guard.py", bash(cmd))[0], 0)


class ProcessKill(unittest.TestCase):
    def test_blocks(self):
        for cmd in (
            'pkill -f "npm test"',
            "killall node",
            "kill -1",
            "/usr/bin/pkill node",
            "kill -9 -1",
        ):
            with self.subTest(cmd=cmd):
                self.assertEqual(run("process_kill_guard.py", bash(cmd))[0], 2)

    def test_allows(self):
        self.assertEqual(run("process_kill_guard.py", bash("kill 4242"))[0], 0)


class ExternalSend(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.env = {"HOME": self.tmp}

    def call(self, tool, inp):
        return run(
            "external_send_guard.py", {"tool_name": tool, "tool_input": inp}, self.env
        )[0]

    def test_blocks_sends(self):
        for tool in (
            "mcp__gmail__send_email",
            "mcp__slack__post_message",
            "mcp__calendar__create_event",
            "mcp__imessage__send",
        ):
            with self.subTest(tool=tool):
                self.assertEqual(
                    self.call(tool, {"to": "pat@example.com", "body": "hi"}), 2
                )
        for cmd in (
            "curl -X POST https://hooks.slack.com/services/T/B/C -d '{}'",
            "curl -X POST https://slack.com/api/chat.postMessage -d text=hi",
            "curl https://api.telegram.org/bot123/sendMessage -d text=hi",
            "curl -X POST https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
        ):
            with self.subTest(cmd=cmd[:40]):
                self.assertEqual(self.call("Bash", {"command": cmd}), 2)

    def test_blocks_touching_tickets(self):
        for tool, inp in (
            (
                "Write",
                {
                    "file_path": "~/.config/claude-send-tickets/abc.json",
                    "content": "{}",
                },
            ),
            ("Bash", {"command": "echo {} > ~/.config/claude-send-tickets/abc.json"}),
        ):
            with self.subTest(tool=tool):
                self.assertEqual(self.call(tool, inp), 2)

    def test_allows_drafts_reads_and_agents(self):
        for tool in (
            "mcp__gmail__create_draft",
            "mcp__gmail__search_threads",
            "mcp__slack__read_channel",
            "SendMessage",
        ):
            with self.subTest(tool=tool):
                self.assertEqual(self.call(tool, {"to": "pat@example.com"}), 0)

    def test_ticket_is_exact_and_single_use(self):
        sys.path.insert(0, HOOKS)
        inp = {"to": "pat@example.com", "body": "hi"}
        raw = json.dumps(
            {"tool": "mcp__gmail__send_email", "input": inp},
            sort_keys=True,
            separators=(",", ":"),
        )
        import hashlib
        import time

        h = hashlib.sha256(raw.encode()).hexdigest()
        folder = os.path.join(self.tmp, ".config", "claude-send-tickets")
        os.makedirs(folder)
        with open(os.path.join(folder, h + ".json"), "w") as f:
            json.dump({"expires": time.time() + 60}, f)
        self.assertEqual(
            self.call(
                "mcp__gmail__send_email", {"to": "pat@example.com", "body": "hi!"}
            ),
            2,
            "a changed body must not match",
        )
        self.assertEqual(self.call("mcp__gmail__send_email", inp), 0)
        self.assertEqual(
            self.call("mcp__gmail__send_email", inp), 2, "a ticket works once"
        )


class ProofBeforeStop(unittest.TestCase):
    def stop(self, text, active=False):
        _, out, _ = run(
            "proof_before_stop.py",
            {"last_assistant_message": text, "stop_hook_active": active},
        )
        return json.loads(out)["decision"] if out.strip() else "allow"

    def test_blocks_bare_claim(self):
        self.assertEqual(self.stop("The bug is fixed and merged."), "block")

    def test_allows_claim_with_proof(self):
        for text in (
            "Merged as 3f9c2ab.",
            "Fixed: 42 passed.",
            "Deployed: https://example.com/run/7",
            "Fixed locally, not verified in the browser.",
        ):
            with self.subTest(text=text):
                self.assertEqual(self.stop(text), "allow")

    def test_never_loops(self):
        self.assertEqual(self.stop("It is done.", active=True), "allow")


if __name__ == "__main__":
    unittest.main()
