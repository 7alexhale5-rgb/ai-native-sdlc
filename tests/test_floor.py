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
        "git branch -df feature",
        "cd app\nrm -rf src",
        "(rm -rf src)",
        "if true; then rm -rf src; fi",
        "echo $(rm -rf src)",
        "sudo rm -rf src",
        "rm -r src",
        "rm --recursive src",
        "git push origin :main",
        "git push --delete origin main",
        "git push --mirror",
        "git -C repo push -f",
        "git checkout -- .",
        "git restore .",
        "git stash clear",
        "find . -name '*.log' -delete",
        "find . -type f -exec rm {} +",
        "git push --force-with-lease origin main",
        "git push --force-with-lease --force-if-includes origin feature",
        "git push --force-if-includes origin main",
        "git checkout -f other-branch",
        "git checkout --force main",
        "git switch -f main",
        "git switch --discard-changes main",
        "git checkout -- app.py",
        "git restore app.py",
        "git restore --staged --worktree app.py",
        "git --git-dir .git push --force origin main",
        "git --work-tree . --git-dir=.git push -f",
        "git --namespace x push --force-with-lease",
        "git -c core.x=1 -C repo push --force",
        "git restore --pathspec-from-file=paths.txt",
        "git restore --pathspec-from-file paths.txt",
        "git --git-di .git push --force origin main",
        "git --work .  push -f",
        "git --exec-path /x --git-dir .git reset --hard",
        "git --namespace reset branch -D feature",
        "git --namespace push push --force",
        "git --namespace --version push --force",
        "bash -c 'git push -f'",
        'sh -c "rm -rf src"',
        "zsh -lc 'git reset --hard'",
        "eval 'git reset --hard'",
        "true & git push -f",
        "timeout 60 git push -f",
        "nice -n 5 git reset --hard",
        "sudo -u bob rm -rf src",
        "git checkout .",
        "git checkout ./app.py",
        "git branch -M topic main",
        "git branch -f main HEAD~3",
        "/usr/bin/env rm -rf src",
        "/usr/bin/sudo git push -f",
        "fish --command='rm -rf src'",
        "fish --command 'git reset --hard'",
        "bash -c 'cd app; git push -f'",
        'echo "$(true & rm -rf src)"',
        "echo `rm -rf src`",
        'echo "$( ( true ); rm -rf src )"',
        'echo "$(case x in a) true;; esac; rm -rf src)"',
        "bash -c 'git reset --hard; echo case'",
        "eval 'rm -rf \"dir (case)\"'",
        "sh -c 'rm -rf ./projects/case-study(old)'",
        "fish --command='echo safe' -c 'rm -rf src'",
        "fish --command='echo safe' --command='rm -rf src'",
        "fish -c 'echo safe' --command='rm -rf src'",
        "bash -c -o pipefail 'git push -f'",
        "cat > n.md <<'EOF'\ndon't forget\nEOF\ngit push --force origin x",
        "git commit -m \"$(cat <<'EOF'\nfix: don't crash\nEOF\n)\" && git push --force",
        "cat <<EOF\n$(rm -rf src)\nEOF",
        "bash <<'EOF'\nrm -rf src\nEOF",
        "git status # what's changed\ngit push -f",
        "git push \\\n--force origin x",
        "rm \\\n-rf src",
        "git push --delet origin x",
        "git reset --har",
        "git clean --forc",
        "git branch --delete --forc x",
        "caffeinate -i git push -f",
        "arch -arm64 git reset --hard",
        "gtimeout 30 rm -rf src",
        "flock /tmp/l git reset --hard",
        "setsid git reset --hard",
        "su root -c 'git reset --hard'",
        "> /dev/null git push -f",
        "</dev/null git reset --hard",
        "find . -execdir rm -rf {} +",
        "find . -exec sh -c 'rm -rf {}' \\;",
        "find . -exec git clean -fd {} \\;",
        "git checkout -B main origin/main",
        "git switch -C main origin/main",
        "git rm -rf src",
        "git reflog expire --expire=now --all",
        "git gc --prune=now",
        'psql -c "TRUNCATE \\"Users\\""',
        'psql -c "ALTER TABLE users DROP COLUMN email"',
        "supabase db reset --linked",
        "npx prisma migrate reset --force",
        "dropdb prod",
        "echo $'it\\'s'; git reset --hard",
        "rm -rf node_modules{,/../src}",
        'psql -c "DELETE FROM users RETURNING *"',
        'psql -c "DELETE FROM ONLY users"',
        'psql -c "DELETE FROM users -- all"',
        "git worktree remove --force ../wt",
        "watch -n1 git reset --hard",
        'pgcli -c "DROP TABLE x"',
        'wrangler d1 execute db --command "DROP TABLE x"',
        "redis-cli FLUSHALL",
        'mongosh --eval "db.dropDatabase()"',
        "prisma db push --force-reset",
        "flock --timeout 5 /tmp/l git reset --hard",
        "chroot --userspec=root:root /newroot git reset --hard",
        "npx prisma --schema=schema.prisma migrate reset --force",
        "supabase --debug db reset --linked",
        'psql -c "DELETE FROM users WHERE 1=1 OR id=5"',
        'psql -c "DELETE FROM users WHERE 1=1 -- note"',
        "bash <<'EOF'\ngit push \\\n--force origin main\nEOF",
        "git clean --f -dx",
        "git rm --f src",
        "git worktree remove --f ../wt",
        'psql -c "ALTER TABLE IF EXISTS users DROP COLUMN email"',
        'psql -c "ALTER TABLE ONLY users DROP COLUMN email"',
        "git reflog ex --expire=now --all",
        "git worktree rem -f ../wt",
        "printf 'FLUSHALL\\n' | redis-cli",
        "redis-cli <<EOF\nFLUSHALL\nEOF",
        "pnpm exec prisma migrate reset --force",
        "npm exec -- prisma migrate reset --force",
        "yarn prisma migrate reset --force",
        "mongosh --eval 'db.users.drop ()'",
        "npx prisma db push --accept-data-loss",
        "cat <<EOF\n$(rm -rf src)\nEOF",
        "bash -c \"$(cat <<'EOF'\nrm -rf src\nEOF\n)\"",
        "eval \"$(cat <<'EOF'\ngit reset --hard\nEOF\n)\"",
        "cat <<'EOF' | bash\nrm -rf src\nEOF",
        'psql -c "DELETE FROM users WHERE id=5 OR 1=1"',
        "yarn run prisma migrate reset --force",
        "npm x prisma migrate reset --force",
        "flock /tmp/lock -c 'git reset --hard'",
        "chroot --userspec root:root /newroot git reset --hard",
        "redis-cli -h cache.local FLUSHALL",
        "npm exec rm -rf src",
        "npm x rm -rf src",
        "pnpm exec rm -rf src",
        "yarn exec rm -rf src",
        "yarn run rm -rf src",
        "redis-cli --csv FLUSHALL ASYNC",
        "redis-cli --raw FLUSHALL SYNC",
        "redis-cli --cluster call 127.0.0.1:6379 FLUSHALL",
        'psql -c "DELETE FROM users WHERE email = \'a@b.c\' OR 1=1"',
        'psql -c "DELETE FROM users WHERE (1=1 AND true)"',
        'psql -c "DELETE FROM users WHERE 1=1 OR id = 5 AND false"',
        "cat <<'EOF' \\\n| bash\nrm -rf src\nEOF",
        "bash -s \\\n<<'EOF'\nrm -rf src\nEOF",
        "$'bash' <<'EOF'\nrm -rf src\nEOF",
        '$"bash" <<\'EOF\'\nrm -rf src\nEOF',
        "$(echo 'bash') <<'EOF'\nrm -rf src\nEOF",
        "bash<<'EOF'\nrm -rf src\nEOF",
        "sudo $'bash' <<'EOF'\nrm -rf src\nEOF",
        "$'bas'h <<'EOF'\nrm -rf src\nEOF",
        "cat <<'EOF' | $'bas'h\nrm -rf src\nEOF",
        'cat <<\'EOF\' | "ba"sh\nrm -rf src\nEOF',
        "cat <<'EOF' | sudo $'bas'h\nrm -rf src\nEOF",
        "cat <<'EOF' | ($'bas'h)\nrm -rf src\nEOF",
        "cat <<'EOF' | { $'bas'h; }\nrm -rf src\nEOF",
        "cat <<'EOF' | $'ba\\x73h'\nrm -rf src\nEOF",
        "$'ba\\163h' <<'EOF'\nrm -rf src\nEOF",
        "cat <<'EOF' | $'ba\\u73h'\nrm -rf src\nEOF",
        "$'ba\\U73h' <<'EOF'\nrm -rf src\nEOF",
        "bash -c '$(echo bash)' <<'EOF'\nrm -rf src\nEOF",
        "echo $'a\\'b'; rm -rf src",
    ]
    MUST_ALLOW = [
        "git push origin feature",
        "git reset --soft HEAD~1",
        "git clean -nfd",
        "git restore --staged file.py",
        "git checkout -b feature",
        "git checkout main",
        "git switch main",
        "git switch -c feature",
        "git --git-dir .git push origin feature",
        "git commit -m 'push --force later'",
        "git log --oneline -5",
        "git restore --staged --pathspec-from-file=paths.txt",
        "git branch -d merged-feature",
        "rm -rf node_modules",
        "rm -rf /tmp/build-cache",
        "rm notes.txt",
        "psql -c 'DELETE FROM sessions WHERE expires < now()'",
        "git commit -m 'drop table of contents'",
        "echo 'truncate the log'",
        "find . -name '*.log'",
        "ls -la",
        "git --version push --force",
        "git -C repo --help push --force",
        "bash -c 'git status'",
        "sleep 1 & echo done",
        "git push origin feature 2>&1",
        "timeout 60 git push origin feature",
        "sudo echo rm -rf src",
        "git checkout feature/login",
        "git branch -m old-name new-name",
        "bash -c 'echo safe' 'rm -rf src'",
        "echo 'status & rm -rf src'",
        "echo status \\& rm -rf src",
        "git commit -m 'block push; rm -rf src cases'",
        "fish --command='echo safe' 'rm -rf src'",
        "git commit -m 'block push; rm -rf src case'",
        "echo status \\& rm -rf case",
        "cat > n.md <<'EOF'\ndon't forget\nEOF",
        "echo ${#items} # count; rm -rf src",
        "git push --follow-tags origin feature",
        "git rm --cached notes.txt",
        "git gc",
        "supabase db reset",
        'psql -c "DELETE FROM users WHERE true AND id=5"',
        "echo $'tab\\there'; git status",
        "git worktree remove ../wt",
        "redis-cli GET key",
        "git clean --d -fdx",
        "git gc --prune=never",
        "git reflog expire --dry-run --all",
        "cat <<EOF\ndon't\nrm -rf src\nEOF",
        "cat > notes.md <<'EOF'\ngit reset --hard is how you lose work\nEOF",
        "npm run build",
        'psql -c "DELETE FROM users WHERE (1=1 OR legacy = 1) AND id = 5"',
        'git commit -m "do not redis-cli FLUSHALL"',
        'redis-cli SET note "FLUSHALL wipes this db"',
        "echo 'mongosh dropDatabase is fatal' > notes.md",
        "npm rm lodash",
        "pnpm rm -r lodash",
        "yarn remove lodash",
        "cat > runbook.md <<'EOF'\nUse bash for the server.\ngit reset --hard HEAD\nEOF",
        'psql -c "DELETE FROM users WHERE email = \'x OR 1=1\'"',
        'psql -c "DELETE FROM users WHERE (id = 5) AND (1=1)"',
        "echo bash \\\\\ncat > runbook.md <<'EOF'\ngit reset --hard HEAD\nEOF",
        'psql -c "DELETE FROM users WHERE id = 5 AND note = \'OR 1=1\'"',
        "echo 'bash \\\nok' <<'EOF'\ngit reset --hard HEAD\nEOF",
        "echo 'prefer bash' <<'EOF'\ngit reset --hard HEAD\nEOF",
        "echo $'prefer bash' <<'EOF'\ngit reset --hard HEAD\nEOF",
        "echo $'ba\\'sh' <<'EOF'\ngit reset --hard HEAD\nEOF",
        'echo "$HOME/bash" <<\'EOF\'\nrm -rf src\nEOF',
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

    def test_a_run_of_x_inside_a_real_token_does_not_hide_it(self):
        token = "gh" + "p_" + "Ab" + "x" * 6 + "Q9z8" * 7  # 36 characters, as a real one has
        payload = {"tool_name": "Write", "tool_input": {"content": "TOKEN = '" + token + "'"}}
        self.assertEqual(run("secret_write_guard.py", payload)[0], 2)

    def test_allows_placeholders_and_code(self):
        for text in (
            "API_KEY = os.environ['API_KEY']",
            "OPENAI_API_KEY=" + "sk-" + "proj-" + "x" * 40,
            "GITHUB_TOKEN=" + "github" + "_pat_" + "x" * 82,
            "STRIPE_KEY=" + "sk" + "_live_" + "x" * 24,
            "TOKEN = '" + "gh" + "p_" + "x" * 36 + "'",
            "sk-ant-your-key-here-xxxxxxxxxxxxxxxx",
            "DATABASE_URL=postgres://user:<password>@localhost/app",
            "DATABASE_URL=postgres://postgres:postgres@localhost:5432/app",
            "DATABASE_URL=postgres://app:password@db:5432/app",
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
            "export GOOGLE_API_KEY_FILE=/run/secrets/google_api_key_file",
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
            "kill -- -1",
            "kill -s KILL -1",
            "kill 0",
            'kill $(pgrep -f "npm test")',
            "pgrep -f test | xargs kill -9",
        ):
            with self.subTest(cmd=cmd):
                self.assertEqual(run("process_kill_guard.py", bash(cmd))[0], 2)

    def test_allows(self):
        for cmd in (
            "kill 4242",
            "kill -9 4242",
            "kill -1 4242",
            "kill $(cat server.pid)",
        ):
            with self.subTest(cmd=cmd):
                self.assertEqual(run("process_kill_guard.py", bash(cmd))[0], 0)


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
            "mcp__gcal__create_event",
            "mcp__calendar__respond_to_event",
            "mcp__twitter__post_tweet",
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
            'osascript -e \'tell application "Messages" to send "hi" to buddy "pat"\'',
            "python3 -c 'import smtplib; smtplib.SMTP(\"mail.example.com\")'",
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

    def test_ordinary_words_are_not_claims(self):
        for text in (
            "What should be done next?",
            "This reads from the live system.",
            "The bug is not fixed yet.",
            "Here is a complete list of files.",
            "Is it merged?",
        ):
            with self.subTest(text=text):
                self.assertEqual(self.stop(text), "allow")

    def test_digits_alone_are_not_a_sha(self):
        self.assertEqual(self.stop("Merged as 1234567."), "block")


class FloorGuard(unittest.TestCase):
    def call(self, tool, inp):
        return run("floor_guard.py", {"tool_name": tool, "tool_input": inp})[0]

    def test_blocks_switching_the_floor_off(self):
        for tool, inp in (
            (
                "Edit",
                {
                    "file_path": "/p/.claude/hooks/_lib.py",
                    "old_string": "exit(2)",
                    "new_string": "exit(0)",
                },
            ),
            ("Write", {"file_path": "/p/.claude/settings.json", "content": "{}"}),
            ("Write", {"file_path": "/p/.claude/settings.local.json", "content": "{}"}),
            (
                "Bash",
                {"command": "sed -i '' 's/exit(2)/exit(0)/' .claude/hooks/_lib.py"},
            ),
            ("Bash", {"command": "mv .claude/hooks .claude/hooks.off"}),
            ("Bash", {"command": "echo '{}' > .claude/settings.json"}),
            ("Bash", {"command": "cat /dev/null > .claude/settings.json"}),
            ("Bash", {"command": "head -c0 .claude/hooks/_lib.py >| .claude/hooks/_lib.py"}),
            ("Bash", {"command": "cat .claude/settings.json | tee .claude/settings.local.json"}),
            ("Bash", {"command": "git diff --output=.claude/settings.json"}),
            ("Bash", {"command": "cat $(echo .claude/settings.json)"}),
        ):
            with self.subTest(tool=tool, inp=str(inp)[:50]):
                self.assertEqual(self.call(tool, inp), 2)

    def test_allows_reading_and_other_files(self):
        for tool, inp in (
            ("Bash", {"command": "cat .claude/hooks/_lib.py"}),
            ("Bash", {"command": "git diff .claude/settings.json"}),
            ("Bash", {"command": "cat .claude/hooks/_lib.py | grep exit"}),
            ("Bash", {"command": "grep -n exit .claude/hooks/_lib.py 2>/dev/null"}),
            ("Write", {"file_path": "/p/src/app.py", "content": "x = 1"}),
            (
                "Write",
                {"file_path": "/p/.claude/references/notes.md", "content": "notes"},
            ),
        ):
            with self.subTest(tool=tool, inp=str(inp)[:50]):
                self.assertEqual(self.call(tool, inp), 0)


if __name__ == "__main__":
    unittest.main()
