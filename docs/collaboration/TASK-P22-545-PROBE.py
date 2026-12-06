"""TASK-P22-545 probe blocks (verbatim record of what ran).

Route: Friday Bridge `run_shell`, server 2 (Oracle Server 2,
friday-universe-vnic-2) explicitly on every call. Read-only commands only:
df / du / find / journalctl / systemctl reads / ls / grep / head.
No writes, no deletes, no service touches on S2.
Evidence: docs/collaboration/TASK-P22-545-EVIDENCE.md
"""
BLOCKS = {
    "A_df": (
        "date -u; date; hostname; df -h / /opt 2>/dev/null; df -i /; echo ---; "
        "ls -lh /swapfile /swap.img 2>/dev/null; swapon --show 2>/dev/null; echo ---; "
        "sudo -n journalctl --disk-usage 2>&1 | tail -2"
    ),
    "B_du": (
        "df -B1 / | tail -1; echo ---TOP---; sudo -n du -x -d1 / 2>/dev/null | sort -rn | head -15; "
        "echo ---VAR---; sudo -n du -x -d1 /var 2>/dev/null | sort -rn | head -12; "
        "echo ---OPT---; sudo -n du -x -d1 /opt 2>/dev/null | sort -rn | head -10; "
        "echo ---HOME---; sudo -n du -x -d2 /home 2>/dev/null | sort -rn | head -12"
    ),
    "C_files": (
        "echo ---BACKUPS-DIR---; ls -ld /var/backups; sudo -n du -x -d2 /var/backups 2>/dev/null | sort -rn | head -20; "
        "echo ---BACKUPS-FILES---; sudo -n ls -lt --time-style=long-iso /var/backups | head -25; "
        "echo ---RECENT-8H-BIG---; sudo -n timeout 90 find /var /opt /tmp /home /root -xdev -type f -mmin -480 -size +50M "
        "-printf '%s %TY-%Tm-%TdT%TH:%TM %p\\n' 2>/dev/null | sort -rn | head -30; "
        "echo ---LARGEST---; sudo -n timeout 90 find / -xdev -type f -size +500M "
        "-printf '%s %TY-%Tm-%TdT%TH:%TM %p\\n' 2>/dev/null | sort -rn | head -20"
    ),
    "D_fleetstate": (
        "echo ---FLEETSTATE-CONTENTS---; sudo -n du -x -d1 /var/backups/friday-universe/20261204T025008Z-fleetstate 2>/dev/null | sort -rn | head -15; "
        "sudo -n ls -la --time-style=long-iso /var/backups/friday-universe/20261204T025008Z-fleetstate | head -20; "
        "echo ---SMALL-ONE---; sudo -n ls -laR /var/backups/friday-universe/20261204T024918Z 2>/dev/null | head -15; "
        "echo ---WHO-CREATES---; sudo -n grep -rl fleetstate /etc/systemd/system /etc/cron.d /etc/cron.hourly /usr/local/bin 2>/dev/null | head; "
        "systemctl list-timers --all --no-pager 2>/dev/null | head -30; "
        "echo ---CRON---; sudo -n ls /etc/cron.d/ 2>/dev/null; sudo -n crontab -l 2>/dev/null | head; crontab -l 2>/dev/null | head"
    ),
    "E_creator": (
        "echo ---FILES-CONTENTS---; sudo -n du -x -d1 /var/backups/friday-universe/20261204T025008Z-fleetstate/files 2>/dev/null | sort -rn | head -15; "
        "echo ---CREATOR-SEARCH---; sudo -n timeout 60 grep -rl \"fleetstate\" /opt/friday_universe --include='*.py' --include='*.sh' "
        "--include='*.service' --include='*.timer' 2>/dev/null | grep -v venv | head -10; "
        "echo ---BACKUP-SCRIPTS---; sudo -n timeout 30 find /opt/friday_universe -maxdepth 3 -iname '*backup*' -not -path '*venv*' 2>/dev/null | head -15; "
        "echo ---DISKGUARD---; systemctl list-unit-files --no-pager 2>/dev/null | grep -i -E 'disk|guard' | head; "
        "sudo -n timeout 30 find /opt /usr/local /etc -maxdepth 4 -iname '*disk*guard*' 2>/dev/null | head; "
        "echo ---DF-NOW---; df -B1 / | tail -1; date"
    ),
    "F_units": (
        "echo ---UNITS---; systemctl list-unit-files --no-pager 2>/dev/null | grep -i -E 'backup|fleet-state|fleetstate' | head; "
        "sudo -n grep -l backup /etc/systemd/system/*.service 2>/dev/null | head; "
        "sudo -n grep -h ExecStart /etc/systemd/system/*backup* 2>/dev/null | head; "
        "echo ---ALL-SNAPSHOTS---; sudo -n du -x -d1 /var/backups/friday-universe 2>/dev/null | sort -k2; "
        "echo ---MANIFEST-HEAD---; sudo -n head -c 1200 /var/backups/friday-universe/20261204T025008Z-fleetstate/bundle_manifest.json; echo; "
        "echo ---JOURNAL-BACKUP---; sudo -n journalctl --since '2026-12-03 18:00 UTC' --no-pager 2>/dev/null | grep -i -E 'backup|fleetstate|prune' | tail -25; "
        "echo ---DF---; df -B1 / | tail -1"
    ),
    "G_complete": (
        "echo ---COMPLETE---; for d in 20261204T022025Z-fleetstate 20261204T025008Z-fleetstate; do echo -n \"$d: \"; "
        "sudo -n grep -o '\"complete\": [a-z]*' /var/backups/friday-universe/$d/bundle_manifest.json | head -1; "
        "sudo -n grep -o '\"created_at\": \"[^\"]*\"' /var/backups/friday-universe/$d/bundle_manifest.json | head -1; done; "
        "echo ---GUARD-STATE---; ls -la /var/lib/friday-universe/ 2>&1 | head; "
        "systemctl is-active disk-guard.timer 2>&1; systemctl is-enabled disk-guard.timer 2>&1; "
        "echo ---DF-FINAL---; df -B1 / | tail -1; df -h / | tail -1; date"
    ),
}
