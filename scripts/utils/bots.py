"""
Bot / automation account filter — the single definition for the whole pipeline.

Used by TWIB (scripts/utils/twib_data.py) and loaded by path from
python/automation/jobs/orange_dev/monthly_state.py, so the weekly and monthly
reports always count the same humans.
"""

BOT_LOGINS = {
    "DrahtBot", "auto_drahtbot", "bitcoin", "Copilot", "github-actions",
    "dependabot", "merge-script", "ghost",
}


def is_bot(login) -> bool:
    """True for automation accounts. Exact-match list + GitHub's '[bot]' suffix
    (a substring match on 'bot' would also drop humans whose login contains it)."""
    u = str(login or "")
    return (not u) or u in BOT_LOGINS or u.endswith("[bot]")


# The same accounts keyed by canonical id, for datasets where the bot has no GitHub login
# (e.g. merge-script's own merge commits resolve through its noreply email: build_identities.py
# skips bot noreply emails, and its login only appeared in passive (mentioned) events).
BOT_UUIDS = {
    'auto_bitcoin_core_merge_script',
    'auto_90386131_bitcoin_core_merge_script_users_noreply_github_com',
    'auto_github_actions_bot',
    'auto_drahtbot',
    'auto_dependabot',
    'auto_dependabot_bot',
    'auto_inclusive_coding_bot',
    'auto_pull_bot',
    'auto_github_project_automation_bot',
}
