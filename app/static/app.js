"use strict";

/* ------------------------------------------------------------------ i18n */
const I18N = {
  en: {
    nav_overview: "Overview", nav_buddies: "Buddies", nav_restore: "Restore", nav_settings: "Settings",
    online: "Online", offline: "Connecting…", online_hint: "Outbound only – no port forwarding needed",
    overview: "Overview", your_nas: "Your NAS: {name}", n_connected: "{n} buddies connected", n_connected_1: "1 buddy connected", add_buddy: "+ Add buddy",
    stat_backed: "Backed up at buddies", stat_of: "of {cap} allotted", stat_provide: "You provide",
    stat_provide_sub: "to {n} buddies · {used} used", stat_last: "Last complete backup", never: "Not yet",
    in_sync: "All folders in sync", my_buddies: "My buddies", activity: "Activity", no_activity: "Nothing happened yet.",
    no_buddies: "No buddies yet. Swap Buddy IDs with a friend to start.",
    incoming_title: "Buddy requests", incoming_text: "{name} wants to pair with your NAS.", review: "Review",
    storage_request: "{name} wants to back up at your NAS but you haven't given storage yet.", give_storage: "Give storage",
    st_connected_relay: "Connected · Relay", st_connected_direct: "Connected · Direct", st_offline: "Offline",
    st_waiting: "Waiting for confirmation", st_over_quota: "Over quota at buddy",
    used_of: "{used} of {cap} used", stores_for_you: "stores {used} for you", you_store: "you store {used} for them",
    manage: "Manage", withdraw: "Withdraw",
    add_title: "Add buddy", add_sub: "Swap Buddy IDs any way you like – messenger, email or QR code.",
    step1: "Exchange IDs", step2: "Buddy confirms", step3: "Set storage",
    your_id: "Your Buddy ID", your_id_hint: "Send this ID to your buddy. It contains no IP address – only your public key.",
    login_title: "Log in", login_text: "Enter the password of this Buddy Backup.", password: "Password", login_btn: "Log in",
    setup_title: "Protect Buddy Backup", setup_text: "Choose a password. It protects your keys, pairing and updates – everyone in your network could reach this page otherwise.",
    password2: "Repeat password", setup_code: "Setup code", setup_code_hint: "For safety, setting the first password later than 30 minutes after installing needs the code from ZimaOS Files → {file}",
    setup_btn: "Set password", logout: "Log out", change_pw: "Change password", current_pw: "Current password", new_pw: "New password (min. 8 characters)", pw_changed: "Password changed",
    err_wrong_password: "Wrong password.", err_throttled: "Too many attempts – please wait a moment.", err_setup_code: "Wrong setup code.",
    err_password_short: "Password too short (min. 8 characters).", err_already_set: "A password is already set – please log in.",
    err_password_env: "The password is set in the compose file (BB_UI_PASSWORD) – change it there.", err_login: "Please log in again.", err_forbidden: "Request blocked.",
    err_update_checksum: "The download is damaged (checksum mismatch).",
    upd_available: "Version {v} is available", upd_install: "Install now", upd_check: "Check now", upd_uptodate: "Up to date",
    upd_checked: "checked {ago}", upd_auto: "Install updates automatically", upd_auto_hint: "New versions from GitHub are installed on their own and the app restarts briefly.",
    upd_manual: "Manual update (ZIP file)", upd_downloading: "Downloading {v} · {done} / {total}", upd_source: "Updates from GitHub: {repo}", upd_notes: "What's new",
    err_update_github_access: "GitHub denied access – the repository is private: set BB_GITHUB_TOKEN in the app settings, or make the repository public.",
    err_update_github_none: "No release found on GitHub yet.", err_update_github_network: "GitHub is not reachable right now.",
    err_update_github_off: "GitHub updates are switched off.", err_update_running: "An update is already being installed.",
    stored_at: "Stored in", encrypted: "Encrypted", where_title: "Where things are stored", where_store: "Data you keep for buddies",
    where_store_pattern: "<Buddy> (<ID>)/<Folder>", where_restore: "Your restores", where_config: "App settings and keys",
    share_names: "Show my folder names to my buddies", share_names_hint: "Your buddies then see e.g. \"Photos\" as folder name in their file browser. File names and contents always stay encrypted.",
    hero_start_t: "Let's find you a backup buddy", hero_start_d: "Swap Buddy IDs with a friend – your NAS backs up to theirs, encrypted, no port forwarding.",
    hero_requests_t: "{n} requests waiting for you", hero_requests_t_1: "A request is waiting for you", hero_requests_d: "Review them below.", hero_blocked_t: "Your backup is on hold",
    hero_run_t: "Backup running", hero_nofolders_t: "Pick folders to back up", hero_nofolders_d: "Open a buddy and choose which folders go to them.",
    hero_ok_t: "Your data is safe", hero_ok_d: "Backed up at {n} buddies · last complete backup {ago}",
    add_buddy_short: "Add buddy", left_bytes: "{size} left", offline_hint: "{name}'s NAS is offline right now – the backup continues when it's back.",
    pending_short: "Waiting until your buddy confirms", no_backup_yet: "You don't back up here (yet)", error: "Error",
    local_error: "On this NAS", remote_error: "At {name}", waiting_files: "{n} files still to upload", waiting_files_1: "1 file still to upload",
    waiting_hint: "If this stays here, the files may be changing all the time (open databases, logs) or can't be stored at your buddy – see the messages above.",
    retry: "Retry connection", retrying: "Reconnecting…", st_no_grant: "No storage yet",
    disco_found: "{name}'s NAS was found online.", disco_missing: "{name}'s NAS isn't visible yet – is Buddy Backup running there?",
    pending_tip: "Request not arriving? Ask {name} to enter your Buddy ID too – that pairs you just as well.", copy_my_id: "Copy my ID",
    setup_syncthing: "Downloading Syncthing", setup_packages: "Installing Python packages", setup_starting: "Starting", setup_error: "Error",
    copy: "Copy", copied: "Copied", copy_failed: "Couldn't copy – select the ID and copy it by hand.", enter_id: "Enter your buddy's ID", buddy_id: "Buddy ID", display_name: "Display name",
    request_storage: "Storage you'd like (GB)", send_request: "Send request",
    trust1_t: "No port forwarding.", trust1: "Both NAS connect outbound only, through relays if needed.",
    trust2_t: "End-to-end encrypted.", trust2: "Your buddy only stores encrypted blocks and encrypted file names.",
    trust3_t: "Nothing without a yes.", trust3: "Storage is only used after your buddy confirms.",
    req_new: "New buddy request", req_title: "{name} wants to be your backup buddy",
    check_title: "Security check: compare these words",
    check_text: "{name} sees the same four words. If they match, you're really talking to their NAS.",
    grant_q: "Maximum storage you give {name}", free_here: "Free on your NAS: {free}",
    grant_hint: "{name} chooses how much to use within this limit. You can change it any time.",
    decline: "Decline", accept_grant: "Confirm & give {gb}", custom: "Custom", grant_none: "Only pair, no storage",
    pending_out_t: "Waiting for {name}", pending_out_d: "Ask {name} to open Buddy Backup and confirm your request. Compare these words together:",
    backup_to: "Your backup at {name}", their_grant: "{name} gives you up to {gb}.", no_grant: "{name} hasn't given you storage yet.",
    your_quota: "Your quota", left: "Left within limit: {gb}", selected_size: "Selected folders: {size}",
    too_small: "Your quota is smaller than the selected folders. Your buddy will pause the backup when it's full.",
    over_quota: "Your data at {name} hit the limit – the backup is paused until you raise your quota or {name} gives you more.",
    what: "What gets backed up?", choose: "Choose folders", done: "Done", none_selected: "No folders selected yet.",
    keep_versions: "Keep old versions at buddy", days: "{n} days", save: "Save", saved: "Saved",
    synced: "In sync", syncing: "Uploading · {need} left", paused: "Paused", size_unknown: "calculating…",
    give_to: "Storage you give {name}", give_sub: "Their encrypted data on your NAS: {used}", storage_off: "No storage given",
    remove: "Remove buddy", remove_q: "Remove {name}? Your backup there stops.", remove_data: "Also delete {name}'s data stored here",
    restore: "Restore", restore_sub: "Get your data back from a buddy. Files are decrypted on this NAS into the restore folder.",
    restore_btn: "Restore", restore_running: "Restoring · {pct}%", restore_done: "Restored to {path}",
    restore_finish: "Finish", restore_hint: "After finishing, the backup of this folder stays paused until you resume it.",
    resume: "Resume backup", resume_q: "Resume the backup of this folder? Make sure the folder contains your data again – the copy at your buddy will be updated to match.",
    nothing_restore: "No backups yet.",
    settings: "Settings", nas_name: "Name shown to buddies", upload_limit: "Upload limit (KiB/s, 0 = unlimited)",
    download_limit: "Download limit (KiB/s, 0 = unlimited)", kit: "Recovery kit",
    kit_text: "Without this file you cannot get your backups back if this NAS dies. It contains your Buddy ID and the encryption keys, protected with a passphrase.",
    passphrase: "Passphrase (min. 10 characters)", passphrase2: "Repeat passphrase", kit_download: "Download recovery kit",
    kit_import: "Restore from recovery kit", kit_import_text: "Use on a new or reset NAS. This replaces this NAS's identity.",
    kit_file: "Recovery kit file", kit_imported: "Recovery kit imported. Backups are paused – restore your data first.",
    mismatch: "Passphrases don't match", kit_missing: "Download your recovery kit – without it a dead NAS means lost backups.",
    safe_mode: "Recovered from a recovery kit: all backups are paused. Restore your folders, then resume them.",
    about: "About", version: "Version", connectivity: "Connectivity", lang_label: "Language",
    theme_dark: "Switch to dark mode", theme_light: "Switch to light mode",
    ev_buddy_added: "Buddy request sent to {name}", ev_request_accepted: "You confirmed {name} ({gb} GB)",
    ev_request_declined: "You declined {name}", ev_buddy_removed: "{name} removed", ev_restore_started: "Restore of {folder} from {name} started",
    ev_quota_paused: "{name}'s data paused: quota reached", ev_quota_resumed: "{name}'s data resumed",
    ev_backup_done: "Backup to {name} complete", ev_kit_imported: "Recovery kit imported",
    err_invalid_id: "That doesn't look like a valid Buddy ID.", err_own_id: "That's your own Buddy ID.",
    err_syncthing: "The sync service is not reachable.", err_path_outside: "Folder is outside the data folder.",
    err_path_missing: "Folder not found.", err_path_restore: "The restore folder can't be backed up.",
    err_restore_running: "A restore of this folder is already running.", err_unknown_folder: "Unknown folder.",
    err_unknown_buddy: "Unknown buddy.", err_passphrase_too_short: "Passphrase too short (min. 10 characters).",
    err_kit_invalid: "Not a valid recovery kit.", err_kit_wrong_passphrase: "Wrong passphrase.",
    err_kit_external: "Not available in this setup.", err_generic: "Something went wrong.",
    updates: "Updates", current_version: "Installed version", update_upload: "Install update", update_file: "Update package (.zip)",
    update_text: "Upload a Buddy Backup update package. The app restarts, your buddies, keys and settings stay.",
    update_running: "Installing update and restarting…", update_done: "Updated to {v}", older_versions: "Other installed versions",
    switch_to: "Switch to {v}", switch_q: "Switch to version {v}? The app restarts.", whats_new: "What's new in {v}",
    rolled_back: "Version {v} kept crashing and was rolled back automatically.", dismiss: "Dismiss", got_it: "Got it",
    update_dev: "Updates are only available in the installed app.", ev_updated: "Updated to version {version}",
    err_update_too_big: "The file is too big.", err_update_not_zip: "That's not a ZIP file.", err_update_no_manifest: "No manifest.json in the package.",
    err_update_wrong_app: "This is not a Buddy Backup package.", err_update_incomplete: "The package is incomplete.",
    err_update_bad_path: "The package contains unsafe paths.", err_update_unknown_version: "Unknown version.",
    err_update_unmanaged: "Updates are only available in the installed app.",
    cancel: "Cancel", just_now: "just now", min_ago: "{n} min ago", h_ago: "{n} h ago", d_ago: "{n} days ago",
  },
  de: {
    nav_overview: "Übersicht", nav_buddies: "Buddies", nav_restore: "Wiederherstellen", nav_settings: "Einstellungen",
    online: "Online", offline: "Verbinde…", online_hint: "Nur ausgehend – keine Portfreigabe nötig",
    overview: "Übersicht", your_nas: "Dein NAS: {name}", n_connected: "{n} Buddies verbunden", n_connected_1: "1 Buddy verbunden", add_buddy: "+ Buddy hinzufügen",
    stat_backed: "Gesichert bei Buddies", stat_of: "von {cap} zugeteilt", stat_provide: "Du stellst bereit",
    stat_provide_sub: "für {n} Buddies · {used} belegt", stat_last: "Letztes vollständiges Backup", never: "Noch keins",
    in_sync: "Alle Ordner synchron", my_buddies: "Meine Buddies", activity: "Aktivität", no_activity: "Noch nichts passiert.",
    no_buddies: "Noch keine Buddies. Tausch mit einem Freund die Buddy-IDs, um loszulegen.",
    incoming_title: "Buddy-Anfragen", incoming_text: "{name} möchte sich mit deinem NAS verbinden.", review: "Ansehen",
    storage_request: "{name} möchte bei dir sichern, du hast aber noch keinen Speicher freigegeben.", give_storage: "Speicher freigeben",
    st_connected_relay: "Verbunden · Relay", st_connected_direct: "Verbunden · Direkt", st_offline: "Offline",
    st_waiting: "Wartet auf Bestätigung", st_over_quota: "Kontingent beim Buddy voll",
    used_of: "{used} von {cap} genutzt", stores_for_you: "speichert {used} für dich", you_store: "du speicherst {used} für ihn/sie",
    manage: "Verwalten", withdraw: "Zurückziehen",
    add_title: "Buddy hinzufügen", add_sub: "Tauscht eure Buddy-IDs aus – egal wie: Messenger, Mail oder QR-Code.",
    step1: "IDs austauschen", step2: "Buddy bestätigt", step3: "Speicher festlegen",
    your_id: "Deine Buddy-ID", your_id_hint: "Schick diese ID an deinen Buddy. Sie enthält keine IP-Adresse – nur deinen öffentlichen Schlüssel.",
    login_title: "Anmelden", login_text: "Gib das Passwort dieses Buddy Backups ein.", password: "Passwort", login_btn: "Anmelden",
    setup_title: "Buddy Backup absichern", setup_text: "Wähle ein Passwort. Es schützt deine Schlüssel, das Verbinden und die Updates – sonst könnte jeder in deinem Netzwerk diese Seite öffnen.",
    password2: "Passwort wiederholen", setup_code: "Setup-Code", setup_code_hint: "Zur Sicherheit braucht das erste Passwort später als 30 Minuten nach der Installation den Code aus ZimaOS Dateien → {file}",
    setup_btn: "Passwort festlegen", logout: "Abmelden", change_pw: "Passwort ändern", current_pw: "Aktuelles Passwort", new_pw: "Neues Passwort (mind. 8 Zeichen)", pw_changed: "Passwort geändert",
    err_wrong_password: "Falsches Passwort.", err_throttled: "Zu viele Versuche – bitte kurz warten.", err_setup_code: "Falscher Setup-Code.",
    err_password_short: "Passwort zu kurz (mind. 8 Zeichen).", err_already_set: "Es ist schon ein Passwort gesetzt – bitte anmelden.",
    err_password_env: "Das Passwort steht in der Compose-Datei (BB_UI_PASSWORD) – bitte dort ändern.", err_login: "Bitte melde dich erneut an.", err_forbidden: "Anfrage blockiert.",
    err_update_checksum: "Der Download ist beschädigt (Prüfsumme stimmt nicht).",
    upd_available: "Version {v} ist verfügbar", upd_install: "Jetzt installieren", upd_check: "Jetzt prüfen", upd_uptodate: "Aktuell",
    upd_checked: "geprüft {ago}", upd_auto: "Updates automatisch installieren", upd_auto_hint: "Neue Versionen von GitHub werden selbstständig installiert, die App startet dabei kurz neu.",
    upd_manual: "Manuelles Update (ZIP-Datei)", upd_downloading: "Lade {v} · {done} / {total}", upd_source: "Updates von GitHub: {repo}", upd_notes: "Was ist neu",
    err_update_github_access: "GitHub verweigert den Zugriff – das Repository ist privat: BB_GITHUB_TOKEN in den App-Einstellungen setzen oder das Repository öffentlich machen.",
    err_update_github_none: "Auf GitHub gibt es noch keinen Release.", err_update_github_network: "GitHub ist gerade nicht erreichbar.",
    err_update_github_off: "GitHub-Updates sind ausgeschaltet.", err_update_running: "Es wird schon ein Update installiert.",
    stored_at: "Gespeichert in", encrypted: "Verschlüsselt", where_title: "Wo liegt was?", where_store: "Daten, die du für Buddies speicherst",
    where_store_pattern: "<Buddy> (<ID>)/<Ordner>", where_restore: "Deine Wiederherstellungen", where_config: "App-Einstellungen und Schlüssel",
    share_names: "Meine Ordnernamen meinen Buddies zeigen", share_names_hint: "Deine Buddies sehen dann z. B. \"Photos\" als Ordnernamen in ihrem Dateibrowser. Dateinamen und Inhalte bleiben immer verschlüsselt.",
    hero_start_t: "Such dir einen Backup-Buddy", hero_start_d: "Tausch mit einem Freund die Buddy-IDs – dein NAS sichert verschlüsselt auf seins, ohne Portfreigabe.",
    hero_requests_t: "{n} Anfragen warten auf dich", hero_requests_t_1: "Eine Anfrage wartet auf dich", hero_requests_d: "Schau sie dir unten an.", hero_blocked_t: "Dein Backup wartet",
    hero_run_t: "Backup läuft", hero_nofolders_t: "Wähle Ordner zum Sichern", hero_nofolders_d: "Öffne einen Buddy und wähle, welche Ordner zu ihm gehen.",
    hero_ok_t: "Deine Daten sind sicher", hero_ok_d: "Gesichert bei {n} Buddies · letztes vollständiges Backup {ago}",
    add_buddy_short: "Buddy hinzufügen", left_bytes: "noch {size}", offline_hint: "Das NAS von {name} ist gerade offline – das Backup läuft weiter, sobald es wieder da ist.",
    pending_short: "Wartet, bis dein Buddy bestätigt", no_backup_yet: "Du sicherst hier (noch) nicht", error: "Fehler",
    local_error: "Auf diesem NAS", remote_error: "Bei {name}", waiting_files: "{n} Dateien noch hochzuladen", waiting_files_1: "1 Datei noch hochzuladen",
    waiting_hint: "Bleibt das hier stehen, ändern sich die Dateien vermutlich ständig (offene Datenbanken, Logs) oder können beim Buddy nicht gespeichert werden – siehe Meldungen oben.",
    retry: "Verbindung erneut versuchen", retrying: "Verbinde neu…", st_no_grant: "Noch kein Speicher",
    disco_found: "Das NAS von {name} wurde online gefunden.", disco_missing: "Das NAS von {name} ist noch nicht sichtbar – läuft Buddy Backup dort?",
    pending_tip: "Anfrage kommt nicht an? Bitte {name}, auch deine Buddy-ID einzugeben – das verbindet euch genauso.", copy_my_id: "Meine ID kopieren",
    setup_syncthing: "Syncthing wird geladen", setup_packages: "Python-Pakete werden installiert", setup_starting: "Wird gestartet", setup_error: "Fehler",
    copy: "Kopieren", copied: "Kopiert", copy_failed: "Kopieren nicht möglich – ID markieren und von Hand kopieren.", enter_id: "ID deines Buddys eingeben", buddy_id: "Buddy-ID", display_name: "Anzeigename",
    request_storage: "Gewünschter Speicher (GB)", send_request: "Anfrage senden",
    trust1_t: "Keine Portfreigabe.", trust1: "Beide NAS verbinden sich nur ausgehend, notfalls über Relays.",
    trust2_t: "Ende-zu-Ende verschlüsselt.", trust2: "Dein Buddy speichert nur verschlüsselte Blöcke und verschlüsselte Dateinamen.",
    trust3_t: "Nichts ohne Ja.", trust3: "Speicher wird erst nach Bestätigung genutzt.",
    req_new: "Neue Buddy-Anfrage", req_title: "{name} möchte dein Backup-Buddy werden",
    check_title: "Sicherheitscheck: Wörter vergleichen",
    check_text: "{name} sieht dieselben vier Wörter. Stimmen sie überein, sprichst du wirklich mit diesem NAS.",
    grant_q: "Wie viel stellst du {name} maximal bereit?", free_here: "Frei auf deinem NAS: {free}",
    grant_hint: "{name} legt innerhalb dieses Limits selbst fest, wie viel genutzt wird. Du kannst es jederzeit ändern.",
    decline: "Ablehnen", accept_grant: "Bestätigen & {gb} freigeben", custom: "Eigener Wert", grant_none: "Nur verbinden, kein Speicher",
    pending_out_t: "Warte auf {name}", pending_out_d: "Bitte {name}, Buddy Backup zu öffnen und deine Anfrage zu bestätigen. Vergleicht dabei diese Wörter:",
    backup_to: "Dein Backup bei {name}", their_grant: "{name} gibt dir bis zu {gb}.", no_grant: "{name} hat dir noch keinen Speicher gegeben.",
    your_quota: "Dein Kontingent", left: "Noch frei im Limit: {gb}", selected_size: "Ausgewählte Ordner: {size}",
    too_small: "Dein Kontingent ist kleiner als die ausgewählten Ordner. Dein Buddy pausiert das Backup, wenn es voll ist.",
    over_quota: "Deine Daten bei {name} haben das Limit erreicht – das Backup pausiert, bis du dein Kontingent erhöhst oder {name} mehr freigibt.",
    what: "Was wird gesichert?", choose: "Ordner wählen", done: "Fertig", none_selected: "Noch keine Ordner gewählt.",
    keep_versions: "Alte Versionen beim Buddy behalten", days: "{n} Tage", save: "Speichern", saved: "Gespeichert",
    synced: "Synchron", syncing: "Lädt hoch · noch {need}", paused: "Pausiert", size_unknown: "wird berechnet…",
    give_to: "Speicher, den du {name} gibst", give_sub: "Verschlüsselte Daten von ihm/ihr auf deinem NAS: {used}", storage_off: "Kein Speicher",
    remove: "Buddy entfernen", remove_q: "{name} entfernen? Dein Backup dort endet.", remove_data: "Auch die hier gespeicherten Daten von {name} löschen",
    restore: "Wiederherstellen", restore_sub: "Hol deine Daten von einem Buddy zurück. Die Dateien werden auf diesem NAS in den Restore-Ordner entschlüsselt.",
    restore_btn: "Wiederherstellen", restore_running: "Stelle wieder her · {pct} %", restore_done: "Wiederhergestellt nach {path}",
    restore_finish: "Abschließen", restore_hint: "Nach dem Abschließen bleibt das Backup dieses Ordners pausiert, bis du es fortsetzt.",
    resume: "Backup fortsetzen", resume_q: "Backup dieses Ordners fortsetzen? Stell sicher, dass der Ordner wieder deine Daten enthält – die Kopie beim Buddy wird daran angeglichen.",
    nothing_restore: "Noch keine Backups.",
    settings: "Einstellungen", nas_name: "Name, den Buddies sehen", upload_limit: "Upload-Limit (KiB/s, 0 = unbegrenzt)",
    download_limit: "Download-Limit (KiB/s, 0 = unbegrenzt)", kit: "Recovery-Kit",
    kit_text: "Ohne diese Datei bekommst du deine Backups nicht zurück, wenn dieses NAS stirbt. Sie enthält deine Buddy-ID und die Schlüssel, geschützt mit einer Passphrase.",
    passphrase: "Passphrase (mind. 10 Zeichen)", passphrase2: "Passphrase wiederholen", kit_download: "Recovery-Kit herunterladen",
    kit_import: "Aus Recovery-Kit wiederherstellen", kit_import_text: "Für ein neues oder zurückgesetztes NAS. Ersetzt die Identität dieses NAS.",
    kit_file: "Recovery-Kit-Datei", kit_imported: "Recovery-Kit importiert. Backups pausiert – stell zuerst deine Daten wieder her.",
    mismatch: "Passphrasen stimmen nicht überein", kit_missing: "Lade dein Recovery-Kit herunter – ohne es sind bei einem defekten NAS die Backups verloren.",
    safe_mode: "Aus Recovery-Kit wiederhergestellt: alle Backups pausiert. Stell deine Ordner wieder her und setze sie dann fort.",
    about: "Info", version: "Version", connectivity: "Verbindung", lang_label: "Sprache",
    theme_dark: "Zum Darkmode wechseln", theme_light: "Zum hellen Modus wechseln",
    ev_buddy_added: "Buddy-Anfrage an {name} gesendet", ev_request_accepted: "Du hast {name} bestätigt ({gb} GB)",
    ev_request_declined: "Du hast {name} abgelehnt", ev_buddy_removed: "{name} entfernt", ev_restore_started: "Wiederherstellung von {folder} bei {name} gestartet",
    ev_quota_paused: "Daten von {name} pausiert: Kontingent erreicht", ev_quota_resumed: "Daten von {name} laufen wieder",
    ev_backup_done: "Backup zu {name} vollständig", ev_kit_imported: "Recovery-Kit importiert",
    err_invalid_id: "Das sieht nicht nach einer gültigen Buddy-ID aus.", err_own_id: "Das ist deine eigene Buddy-ID.",
    err_syncthing: "Der Sync-Dienst ist nicht erreichbar.", err_path_outside: "Ordner liegt außerhalb des Datenordners.",
    err_path_missing: "Ordner nicht gefunden.", err_path_restore: "Der Restore-Ordner kann nicht gesichert werden.",
    err_restore_running: "Für diesen Ordner läuft schon eine Wiederherstellung.", err_unknown_folder: "Unbekannter Ordner.",
    err_unknown_buddy: "Unbekannter Buddy.", err_passphrase_too_short: "Passphrase zu kurz (mind. 10 Zeichen).",
    err_kit_invalid: "Kein gültiges Recovery-Kit.", err_kit_wrong_passphrase: "Falsche Passphrase.",
    err_kit_external: "In diesem Setup nicht verfügbar.", err_generic: "Etwas ist schiefgelaufen.",
    updates: "Updates", current_version: "Installierte Version", update_upload: "Update installieren", update_file: "Update-Paket (.zip)",
    update_text: "Lade ein Buddy-Backup-Update hoch. Die App startet neu, Buddies, Schlüssel und Einstellungen bleiben erhalten.",
    update_running: "Update wird installiert, App startet neu…", update_done: "Aktualisiert auf {v}", older_versions: "Weitere installierte Versionen",
    switch_to: "Zu {v} wechseln", switch_q: "Zu Version {v} wechseln? Die App startet neu.", whats_new: "Neu in {v}",
    rolled_back: "Version {v} ist wiederholt abgestürzt und wurde automatisch zurückgesetzt.", dismiss: "Ausblenden", got_it: "Alles klar",
    update_dev: "Updates gibt es nur in der installierten App.", ev_updated: "Auf Version {version} aktualisiert",
    err_update_too_big: "Die Datei ist zu groß.", err_update_not_zip: "Das ist keine ZIP-Datei.", err_update_no_manifest: "Keine manifest.json im Paket.",
    err_update_wrong_app: "Das ist kein Buddy-Backup-Paket.", err_update_incomplete: "Das Paket ist unvollständig.",
    err_update_bad_path: "Das Paket enthält unsichere Pfade.", err_update_unknown_version: "Unbekannte Version.",
    err_update_unmanaged: "Updates gibt es nur in der installierten App.",
    cancel: "Abbrechen", just_now: "gerade eben", min_ago: "vor {n} Min.", h_ago: "vor {n} Std.", d_ago: "vor {n} Tagen",
  },
};

const FLAGS = {
  en: '<svg class="flag" aria-hidden="true" viewBox="0 0 60 30"><rect width="60" height="30" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#C8102E" stroke-width="2"/><path d="M30,0 V30 M0,15 H60" stroke="#fff" stroke-width="10"/><path d="M30,0 V30 M0,15 H60" stroke="#C8102E" stroke-width="6"/></svg>',
  de: '<svg class="flag" aria-hidden="true" viewBox="0 0 5 3"><rect width="5" height="1" fill="#000"/><rect y="1" width="5" height="1" fill="#D00"/><rect y="2" width="5" height="1" fill="#FFCE00"/></svg>',
};
const LANGS = [["en", "English"], ["de", "Deutsch"]];

let lang = (() => { try { return localStorage.getItem("bb-lang") || (navigator.language || "en").slice(0, 2); } catch (e) { return "en"; } })();
if (!I18N[lang]) lang = "en";

function tn(key, n, p = {}) { return t(n === 1 && (I18N[lang][key + "_1"] || I18N.en[key + "_1"]) ? key + "_1" : key, { ...p, n }); }
function t(key, p = {}) {
  const s = (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key;
  return s.replace(/\{(\w+)\}/g, (_, k) => (p[k] !== undefined ? p[k] : ""));
}
function esc(v) {
  return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/* --------------------------------------------------------------- helpers */
function fmtBytes(n) {
  if (n === null || n === undefined) return t("size_unknown");
  const u = ["B", "KB", "MB", "GB", "TB"];
  let i = 0; let v = n;
  while (v >= 1000 && i < u.length - 1) { v /= 1000; i++; }
  return `${v >= 100 || i === 0 ? Math.round(v) : v.toFixed(1)} ${u[i]}`.replace(".", lang === "de" ? "," : ".");
}
function fmtGB(gb) { return gb >= 1000 ? `${String(+(gb / 1000).toFixed(2)).replace(".", lang === "de" ? "," : ".")} TB` : `${gb} GB`; }
function ago(ts) {
  if (!ts) return t("never");
  const s = Date.now() / 1000 - ts;
  if (s < 90) return t("just_now");
  if (s < 3600) return t("min_ago", { n: Math.round(s / 60) });
  if (s < 86400) return t("h_ago", { n: Math.round(s / 3600) });
  return t("d_ago", { n: Math.round(s / 86400) });
}
function initials(name) { return esc((name || "?").split(/\s+/).map((w) => w[0]).join("").slice(0, 2).toUpperCase()); }
function relPath(p) { const root = S?.data_dir || ""; return root && p.startsWith(root) ? "DATA" + p.slice(root.length) : p; }
function words(list) { return `<div class="words">${list.map((w) => `<span>${esc(w)}</span>`).join("")}</div>`; }

async function api(method, path, body) {
  const opts = { method, headers: {} };
  if (body instanceof FormData) opts.body = body;
  else if (body !== undefined) { opts.headers["Content-Type"] = "application/json"; opts.body = JSON.stringify(body); }
  const r = await fetch(path, opts);
  const ct = r.headers.get("content-type") || "";
  if (!r.ok) {
    let err = "err_generic";
    if (ct.includes("json")) { const j = await r.json(); err = j.error || err; }
    if (r.status === 401 && err === "err_login" && !path.startsWith("/api/auth")) { AUTH = null; checkAuth(); }
    throw new Error(err);
  }
  return ct.includes("json") ? r.json() : r;
}
async function copyText(text) {
  // navigator.clipboard only exists on https/localhost; NAS UIs usually run on plain http in the LAN.
  if (navigator.clipboard && window.isSecureContext) {
    try { await navigator.clipboard.writeText(text); return true; } catch (e) { /* fall back */ }
  }
  const ta = document.createElement("textarea");
  ta.value = text; ta.setAttribute("readonly", "");
  ta.style.cssText = "position:fixed;top:0;left:0;opacity:0;pointer-events:none";
  document.body.appendChild(ta);
  ta.focus(); ta.select(); ta.setSelectionRange(0, text.length);
  let ok = false;
  try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
  ta.remove();
  return ok;
}

function setHTML(el, html) { if (el._html !== html) { el.innerHTML = html; el._html = html; } }
function flash(el) { if (!el) return; el.classList.remove("saved-flash"); void el.offsetWidth; el.classList.add("saved-flash"); }
function toast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg; el.classList.remove("hidden");
  clearTimeout(toast.tm); toast.tm = setTimeout(() => el.classList.add("hidden"), 3200);
}
function fail(e) { toast(t(e.message && e.message.startsWith("err_") ? e.message : "err_generic")); }

/* ----------------------------------------------------------------- state */
let S = null;          // last /api/status
let U = null;          // last /api/update
let AUTH = null;       // /api/auth while logged out
let modal = null;      // {type, ...}
let picker = null;     // folder picker {buddy, rel, dirs, selected:Set}
const draft = {};      // unsaved form values by key

function route() { const h = location.hash.replace(/^#\/?/, ""); const [page, arg] = h.split("/"); return { page: page || "overview", arg: arg ? decodeURIComponent(arg) : "" }; }
function buddy(id) { return (S?.buddies || []).find((b) => b.id === id); }

/* ---------------------------------------------------------------- chrome */
function renderChrome() {
  document.documentElement.lang = lang;
  const dark = document.documentElement.dataset.theme === "dark";
  const th = document.getElementById("theme");
  th.setAttribute("aria-label", t(dark ? "theme_light" : "theme_dark"));
  setHTML(th, dark
    ? '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#F2C26B" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
    : '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>');
  const open = renderChrome.langOpen;
  const cur = LANGS.find((l) => l[0] === lang);
  setHTML(document.getElementById("lang"), `
    <button type="button" data-action="lang-toggle" aria-haspopup="menu" aria-expanded="${open}" aria-label="${t("lang_label")}: ${cur[1]}">
      ${FLAGS[lang]}<span>${lang.toUpperCase()}</span>
      <svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 9l6 6 6-6"/></svg>
    </button>
    ${open ? `<div role="menu">${LANGS.map(([c, n]) => `<button type="button" role="menuitemradio" aria-checked="${c === lang}" data-action="lang-set" data-lang="${c}">${FLAGS[c]}<span style="flex:1">${n}</span></button>`).join("")}</div>` : ""}`);
  const r = route();
  const pending = (S?.incoming || []).length;
  const items = [["overview", "nav_overview", "grid"], ["buddies", "nav_buddies", "users"], ["restore", "nav_restore", "restore"], ["settings", "nav_settings", "gear"]];
  const active = r.page === "buddy" || r.page === "add" ? "buddies" : r.page;
  setHTML(document.getElementById("nav"), items.map(([p, k, ic]) =>
    `<a href="#/${p}" class="${active === p ? "on" : ""}" ${active === p ? 'aria-current="page"' : ""}>${icon(ic)}${t(k)}${p === "overview" && pending ? `<span class="badge">${pending}</span>` : ""}</a>`).join("") +
    `<div class="side-foot"><div class="row" style="gap:8px;font-weight:500"><span class="dot ${S?.me?.online ? "pulse" : "off"}"></span>${t(S?.me?.online ? "online" : "offline")}</div><div class="muted" style="font-size:12px">${t("online_hint")}</div></div>`);
  document.getElementById("brand-sub").textContent = S?.me?.name || "";
  const conn = (S?.buddies || []).filter((b) => b.connected).length;
  setHTML(document.getElementById("netpill"), S ? `<span class="netpill"><span class="dot ${S.me.online ? "" : "off"}"></span>${tn("n_connected", conn)}</span>` : "");
}

/* ----------------------------------------------------------------- views */
function statusPill(b) {
  if (b.phase === "pending_out") return `<span class="pill warn">${t("st_waiting")}</span>`;
  if (b.mine.wants_backup && b.folders.length && b.theirs && !b.theirs.grant_gb) return `<span class="pill warn">${t("st_no_grant")}</span>`;
  if (b.theirs && b.theirs.over_quota) return `<span class="pill bad">${t("st_over_quota")}</span>`;
  if (b.connected) return `<span class="pill ok">${t(b.connection === "direct" ? "st_connected_direct" : "st_connected_relay")}</span>`;
  return `<span class="pill info">${t("st_offline")}</span>`;
}

const ICONS = {
  grid: '<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/>',
  users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
  restore: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l3 2"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.6 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.6a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/>',
  upload: '<path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/><path d="M7 9l5-5 5 5"/><path d="M12 4v12"/>',
  alert: '<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
  hand: '<path d="M18 11V6a2 2 0 0 0-4 0M14 10V4a2 2 0 0 0-4 0v2M10 10.5V6a2 2 0 0 0-4 0v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/>',
  cloud: '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9z"/>',
  hdd: '<rect x="2" y="13" width="20" height="8" rx="2"/><path d="M6 17h.01M10 17h.01"/><path d="M5 13l2.5-8h9L19 13"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  folder: '<path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2z"/>',
  refresh: '<path d="M21 12a9 9 0 0 1-15 6.7L3 16"/><path d="M3 12a9 9 0 0 1 15-6.7L21 8"/><path d="M21 3v5h-5M3 21v-5h5"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
  key: '<circle cx="7.5" cy="15.5" r="5.5"/><path d="M21 2l-9.6 9.6M15.5 7.5l3 3L22 7l-3-3"/>',
  wifi: '<path d="M5 12.55a11 11 0 0 1 14.08 0M1.42 9a16 16 0 0 1 21.16 0M8.53 16.11a6 6 0 0 1 6.95 0M12 20h.01"/>',
};
function icon(name, size = 18) {
  return `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${ICONS[name] || ""}</svg>`;
}
function hue(id) { let h = 0; for (const c of id || "") h = (h * 31 + c.charCodeAt(0)) % 360; return h; }
function avatar(name, id, cls = "") { return `<div class="avatar ${cls}" style="--h:${hue(id)}" aria-hidden="true">${initials(name)}</div>`; }
function fmtRate(bps) { return bps > 500 ? `${fmtBytes(bps)}/s` : ""; }
function emptyBox(ic, text, extra = "") { return `<div class="empty"><div class="ei">${icon(ic, 24)}</div><div>${text}</div>${extra}</div>`; }

/* why a backup to this buddy can't move right now */
function blockedReason(b) {
  const th = b.theirs || {};
  if (b.phase === "pending_out") return t("st_waiting");
  if (!th.grant_gb) return t("no_grant", { name: esc(b.name) });
  if (th.over_quota) return t("over_quota", { name: esc(b.name) });
  if (!b.connected) return t("offline_hint", { name: esc(b.name) });
  return "";
}

function progressBlock(b, compact) {
  const p = b.progress || {};
  const running = b.connected && p.need > 0;
  const pct = Math.floor(p.pct || 0);
  const right = running ? `${t("left_bytes", { size: fmtBytes(p.need) })}${fmtRate(p.rate_out) ? " · " + fmtRate(p.rate_out) : ""}` : (p.total ? t("synced") : "");
  return `<div class="prog">
    <div class="meta"><span><b>${pct}%</b> · ${fmtBytes(p.total - p.need)} / ${fmtBytes(p.total)}</span><span>${right}</span></div>
    <div class="bar ${compact ? "" : "big"} ${running ? "run" : ""}" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"><i data-k="prog-${esc(b.id)}-${compact ? "c" : "b"}" style="width:${Math.max(pct, p.total ? 1 : 0)}%"></i></div>
  </div>`;
}

function buddyRow(b) {
  const th = b.theirs || {};
  const pending = b.phase === "pending_out";
  const backing = b.mine.wants_backup && b.folders.length;
  const reason = blockedReason(b);
  const lines = [];
  if (b.store_used || b.mine.grant_gb) lines.push(t("you_store", { used: fmtBytes(b.store_used) }) + (b.mine.grant_gb ? ` / ${fmtGB(b.mine.grant_gb)}` : ""));
  return `<div class="buddy ${pending ? "pending" : ""}">
    ${avatar(b.name, b.id, pending ? "warn" : "")}
    <div class="main">
      <div class="row wrap" style="gap:10px"><strong style="font-weight:500">${esc(b.name)}</strong>${statusPill(b)}</div>
      ${pending ? `<div class="muted small">${t("pending_short")}</div>` : backing ? (reason ? `<div class="small" style="color:var(--warn)">${reason}</div>` : progressBlock(b, true)) : `<div class="muted small">${t("no_backup_yet")}</div>`}
      ${lines.length ? `<div class="muted small">${lines.join(" · ")}</div>` : ""}
    </div>
    <a class="btn sm" href="#/buddy/${encodeURIComponent(b.id)}">${t("manage")}</a>
  </div>`;
}

function heroState() {
  const bs = S.buddies;
  const requests = S.incoming.length + bs.filter((b) => b.theirs && b.theirs.wants_backup && !b.mine.grant_gb).length;
  const backing = bs.filter((b) => b.mine.wants_backup && b.folders.length && b.phase === "active");
  if (!bs.length && !S.incoming.length) return { cls: "idle", ic: "users", title: t("hero_start_t"), sub: t("hero_start_d"), cta: `<a class="btn primary" href="#/add">${icon("plus", 16)}${t("add_buddy_short")}</a>` };
  if (requests) return { cls: "warn", ic: "hand", title: tn("hero_requests_t", requests), sub: t("hero_requests_d") };
  const blocked = backing.filter((b) => blockedReason(b) && b.connected);
  if (blocked.length) return { cls: "warn", ic: "alert", title: t("hero_blocked_t"), sub: blockedReason(blocked[0]) };
  const total = backing.reduce((s, b) => s + (b.progress?.total || 0), 0);
  const need = backing.reduce((s, b) => s + (b.progress?.need || 0), 0);
  const rate = backing.reduce((s, b) => s + (b.progress?.rate_out || 0), 0);
  if (need > 0) {
    const pct = total ? Math.floor((100 * (total - need)) / total) : 0;
    return { cls: "run", ic: "upload", title: t("hero_run_t"), sub: `${t("left_bytes", { size: fmtBytes(need) })}${fmtRate(rate) ? " · " + fmtRate(rate) : ""}`, ring: pct };
  }
  if (!backing.length) return { cls: "idle", ic: "folder", title: t("hero_nofolders_t"), sub: t("hero_nofolders_d") };
  const last = Math.max(...backing.map((b) => b.mine.last_backup_at || 0));
  return { cls: "ok", ic: "shield", title: t("hero_ok_t"), sub: t("hero_ok_d", { n: backing.length, ago: ago(last) }) };
}

function viewOverview() {
  const bs = S.buddies;
  let backed = 0, cap = 0, provide = 0, provideUsed = 0, last = 0, nProvide = 0;
  for (const b of bs) {
    const th = b.theirs || {};
    if (b.mine.wants_backup && th.grant_gb) { backed += th.usage_bytes || 0; cap += Math.min(th.grant_gb, b.mine.use_gb || th.grant_gb); }
    if (b.mine.grant_gb) { provide += b.mine.grant_gb; nProvide++; }
    provideUsed += b.store_used || 0;
    last = Math.max(last, b.mine.last_backup_at || 0);
  }
  const h = heroState();
  const requests = bs.filter((b) => b.theirs && b.theirs.wants_backup && !b.mine.grant_gb);
  return `
  <div class="hero ${h.cls}">
    <div class="ic">${icon(h.ic, 28)}</div>
    <div class="txt"><h1>${h.title}</h1><div class="muted" style="margin-top:4px">${h.sub}</div></div>
    ${h.ring !== undefined ? `<div class="ring" data-k="ring" style="--p:${h.ring}"><span>${h.ring}%</span></div>` : ""}
    ${h.cta || ""}
  </div>
  ${notices()}
  ${S.incoming.length ? `<section class="stack"><div class="section-title"><h2>${t("incoming_title")}</h2></div>${S.incoming.map((i) => `
    <div class="buddy pending">${avatar(i.name, i.id, "warn")}
      <div class="main"><strong style="font-weight:500">${esc(i.name)}</strong><div class="muted small">${t("incoming_text", { name: esc(i.name) })}</div></div>
      <button class="btn primary sm" data-action="review" data-id="${esc(i.id)}">${t("review")}</button></div>`).join("")}</section>` : ""}
  ${requests.map((b) => `<div class="buddy pending">${avatar(b.name, b.id)}<div class="main"><strong style="font-weight:500">${esc(b.name)}</strong><div class="muted small">${t("storage_request", { name: esc(b.name) })}</div></div><a class="btn primary sm" href="#/buddy/${encodeURIComponent(b.id)}">${t("give_storage")}</a></div>`).join("")}
  <section class="grid3">
    <div class="card stat stack" style="gap:2px"><div class="ic blue">${icon("cloud")}</div><div class="muted small">${t("stat_backed")}</div><div class="v">${fmtBytes(backed)}</div><div class="muted small">${t("stat_of", { cap: fmtGB(cap) })}</div></div>
    <div class="card stat stack" style="gap:2px"><div class="ic violet">${icon("hdd")}</div><div class="muted small">${t("stat_provide")}</div><div class="v">${fmtGB(provide)}</div><div class="muted small">${t("stat_provide_sub", { n: nProvide, used: fmtBytes(provideUsed) })}</div></div>
    <div class="card stat stack" style="gap:2px"><div class="ic green">${icon("clock")}</div><div class="muted small">${t("stat_last")}</div><div class="v">${ago(last)}</div><div class="muted small">${S.buddies.length ? tn("n_connected", bs.filter((b) => b.connected).length) : ""}</div></div>
  </section>
  <section class="stack"><div class="section-title"><h2>${t("my_buddies")}</h2>${bs.length ? `<a class="btn sm" href="#/add">${icon("plus", 16)}${t("add_buddy_short")}</a>` : ""}</div>
    ${bs.length ? bs.map(buddyRow).join("") : emptyBox("users", t("no_buddies"), `<div style="margin-top:12px"><a class="btn primary" href="#/add">${icon("plus", 16)}${t("add_buddy_short")}</a></div>`)}</section>
  <section class="stack"><h2>${t("activity")}</h2>
    ${S.events.length ? `<div class="list">${S.events.slice(0, 8).map((e) => `<div><span class="row" style="gap:10px"><span class="dot ${e.kind.includes("quota") || e.kind.includes("declined") ? "off" : ""}"></span>${esc(t("ev_" + e.kind, Object.fromEntries(Object.entries(e.params || {}).map(([k, v]) => [k, esc(v)]))))}</span><span class="muted">${ago(e.t)}</span></div>`).join("")}</div>` : emptyBox("clock", t("no_activity"))}
  </section>`;
}

function folderCard(b, f) {
  let st = "";
  let body = "";
  if (f.restore) st = `<span class="pill info">${t("restore")}</span>`;
  else if (f.paused) st = `<span class="pill warn">${t("paused")}</span>`;
  else if (f.error) st = `<span class="pill bad">${t("error")}</span>`;
  else if (f.completion === 100) st = `<span class="pill ok">${t("synced")}</span>`;
  else if (f.completion !== null && f.completion !== undefined) st = `<span class="pill info">${Math.floor(f.completion)}%</span>`;
  if (!f.restore && !f.paused && f.globalBytes) {
    const pct = Math.floor(f.completion || 0);
    const running = f.needBytes > 0 && b.connected && !blockedReason(b);
    body += `<div class="prog"><div class="meta"><span>${fmtBytes(f.globalBytes - (f.needBytes || 0))} / ${fmtBytes(f.globalBytes)}</span><span>${f.needBytes ? t("left_bytes", { size: fmtBytes(f.needBytes) }) : ""}</span></div>
      <div class="bar ${running ? "run" : ""}"><i data-k="f-${esc(f.id)}" style="width:${Math.max(1, pct)}%"></i></div></div>`;
  }
  if (f.error) body += `<div class="note bad">${t("local_error")}: ${esc(f.error)}</div>`;
  const r = f.remote || {};
  if (r.error || (r.errors && r.errors.length)) body += `<div class="note bad">${t("remote_error", { name: esc(b.name) })}: ${esc(r.error || r.errors.join(" · "))}</div>`;
  if (f.pending_files && f.pending_files.length && f.needBytes) {
    body += `<details class="pending"><summary>${tn("waiting_files", f.needItems || f.pending_files.length)}</summary><ul>${f.pending_files.map((x) => `<li><span class="mono">${esc(x.name)}</span> <span class="muted">${fmtBytes(x.size)}</span></li>`).join("")}</ul><div class="muted small" style="margin-top:6px">${t("waiting_hint")}</div></details>`;
  }
  return `<div class="folder"><div class="top"><div class="fi">${icon("folder", 16)}</div><span class="mono small" style="flex:1;word-break:break-all">${esc(relPath(f.path))}</span><span class="muted small">${fmtBytes(f.size)}</span>${st}</div>${body}</div>`;
}

function viewBuddy(id) {
  const b = buddy(id);
  if (!b) return emptyBox("users", t("err_unknown_buddy"));
  const th = b.theirs || {};
  const k = (n) => `${id}:${n}`;
  const useGb = +(draft[k("use")] ?? (b.mine.use_gb || th.grant_gb || 0));
  const grantMax = th.grant_gb || 0;
  const selSize = b.folders.reduce((s, f) => s + (f.size || 0), 0);
  const grant = +(draft[k("grant")] ?? b.mine.grant_gb);
  const keep = +(draft[k("keep")] ?? b.mine.keep_days);
  const pct = grantMax ? Math.min(100, (Math.min(useGb, grantMax) / grantMax) * 100) : 0;
  const selPct = grantMax ? Math.min(100, (selSize / (grantMax * 1e9)) * 100) : 0;
  const reason = blockedReason(b);
  const conn = b.connected ? t(b.connection === "direct" ? "st_connected_direct" : "st_connected_relay") : t("st_offline");
  return `
  <div class="card row wrap" style="gap:16px">
    ${avatar(b.name, b.id, "lg")}
    <div style="flex:1;min-width:220px"><div class="row wrap" style="gap:10px"><h1>${esc(b.name)}</h1>${statusPill(b)}</div>
      <div class="muted mono small" style="word-break:break-all;margin-top:4px">${esc(b.id)}</div></div>
    ${!b.connected ? `<button class="btn sm" data-action="reconnect" data-id="${esc(id)}">${icon("refresh", 16)}${t("retry")}</button>` : ""}
  </div>
  ${b.phase === "pending_out" ? `<div class="check"><div class="t">${t("pending_out_t", { name: esc(b.name) })}</div><div class="d">${t("pending_out_d", { name: esc(b.name) })}</div>${words(b.words)}
    <div class="d">${b.discovered ? t("disco_found", { name: esc(b.name) }) : t("disco_missing", { name: esc(b.name) })}</div>
    <div class="d">${t("pending_tip", { name: esc(b.name) })}</div>
    <div class="row wrap"><button class="btn sm" data-action="copy-id">${icon("link", 16)}${t("copy_my_id")}</button><button class="btn sm" data-action="reconnect" data-id="${esc(id)}">${icon("refresh", 16)}${t("retry")}</button></div></div>` : ""}

  <section class="card stack" style="gap:16px">
    <div class="section-title"><div class="ic blue" style="width:32px;height:32px;border-radius:9px;display:grid;place-items:center">${icon("upload", 16)}</div><h2>${t("backup_to", { name: esc(b.name) })}</h2><span class="muted small">${conn}${fmtRate(b.progress?.rate_out) ? " · ↑ " + fmtRate(b.progress.rate_out) : ""}</span></div>
    ${b.folders.length && b.phase === "active" ? (reason ? `<div class="note warn">${reason}</div>` : progressBlock(b)) : ""}
    ${b.phase === "active" ? (grantMax ? `
      <div class="row wrap" style="justify-content:space-between;align-items:flex-end">
        <div><div class="muted small">${t("your_quota")}</div><div id="quota-val" style="font-size:32px;font-weight:500;line-height:1.15">${fmtGB(Math.min(useGb, grantMax))}</div></div>
        <div class="muted small" style="text-align:right">${t("their_grant", { name: esc(b.name), gb: fmtGB(grantMax) })}<br>${t("left", { gb: fmtGB(Math.max(0, grantMax - Math.min(useGb, grantMax))) })}</div>
      </div>
      <div class="stack" style="gap:6px">
        <div class="bar big" style="position:relative"><i id="quota-bar" data-k="quota-${esc(id)}" style="width:${pct}%"></i><span aria-hidden="true" style="position:absolute;top:0;bottom:0;left:${selPct}%;width:2px;background:#E8A33D"></span></div>
        <input type="range" min="1" max="${grantMax}" step="1" value="${Math.min(useGb, grantMax)}" data-draft="${k("use")}" aria-label="${t("your_quota")}">
        <div class="row small muted" style="justify-content:space-between"><span>1 GB</span><span style="color:var(--warn)">${t("selected_size", { size: fmtBytes(selSize) })}</span><span>${fmtGB(grantMax)}</span></div>
      </div>
      ${selSize > Math.min(useGb, grantMax) * 1e9 ? `<div class="note warn">${t("too_small")}</div>` : ""}
    ` : "") : ""}
    <div class="stack" style="gap:10px">
      <div class="row"><h2 style="flex:1">${t("what")}</h2><button class="btn sm" data-action="pick" data-id="${esc(id)}">${icon("folder", 16)}${t("choose")}</button></div>
      ${picker && picker.buddy === id ? pickerView() : ""}
      ${b.folders.length ? b.folders.map((f) => folderCard(b, f)).join("") : emptyBox("folder", t("none_selected"))}
    </div>
    <div class="row wrap" style="align-items:flex-end;gap:12px">
      <label class="field" style="min-width:220px">${t("keep_versions")}
        <select data-draft="${k("keep")}">${[7, 14, 30, 60, 90, 180, 365].map((n) => `<option value="${n}" ${n === keep ? "selected" : ""}>${t("days", { n })}</option>`).join("")}</select></label>
      <button class="btn primary" data-action="save-backup" data-id="${esc(id)}">${t("save")}</button>
    </div>
  </section>

  <section class="card stack" style="gap:14px">
    <div class="section-title"><div class="ic violet" style="width:32px;height:32px;border-radius:9px;display:grid;place-items:center">${icon("hdd", 16)}</div><h2>${t("give_to", { name: esc(b.name) })}</h2></div>
    <div class="muted small">${t("give_sub", { used: fmtBytes(b.store_used) })}${S.free_store_bytes ? " · " + t("free_here", { free: fmtBytes(S.free_store_bytes) }) : ""}</div>
    ${b.store_detail && b.store_detail.length ? `<div class="stack" style="gap:8px">
      <div class="row small" style="gap:8px">${icon("folder", 16)}<span class="muted">${t("stored_at")}</span><span class="mono" style="word-break:break-all">${esc(relPath(b.store_path))}</span></div>
      ${b.store_detail.map((d) => `<div class="folder"><div class="top"><div class="fi" style="background:var(--violet-bg);color:var(--violet)">${icon("key", 16)}</div><span class="mono small" style="flex:1;word-break:break-all">${esc(d.label)}</span><span class="muted small">${fmtBytes(d.size)}</span>${d.paused ? `<span class="pill warn">${t("paused")}</span>` : `<span class="pill info">${t("encrypted")}</span>`}</div></div>`).join("")}
    </div>` : ""}
    ${b.mine.grant_gb ? `<div class="prog"><div class="meta"><span>${fmtBytes(b.store_used)} / ${fmtGB(b.mine.grant_gb)}</span><span>${fmtRate(b.progress?.rate_in) ? "↓ " + fmtRate(b.progress.rate_in) : ""}</span></div><div class="bar"><i style="width:${Math.min(100, (b.store_used / (b.mine.grant_gb * 1e9)) * 100)}%"></i></div></div>` : ""}
    ${presetButtons(k("grant"), grant, [0, 250, 500, 1000])}
    <div class="row wrap"><label class="field" style="flex:1;min-width:180px">${t("custom")} (GB)<input type="number" min="0" value="${grant}" data-draft="${k("grant")}"></label>
      <button class="btn primary" style="align-self:flex-end" data-action="save-grant" data-id="${esc(id)}">${t("save")}</button></div>
    <div class="muted small">${t("grant_hint", { name: esc(b.name) })}</div>
  </section>

  <section class="box stack" style="gap:12px">
    <label class="row small" style="gap:10px"><input type="checkbox" data-draft="${k("deldata")}" ${draft[k("deldata")] ? "checked" : ""}>${t("remove_data", { name: esc(b.name) })}</label>
    <div><button class="btn danger" data-action="remove" data-id="${esc(id)}">${t("remove")}</button></div>
  </section>`;
}

function notices() {
  const out = [];
  const gh = U?.github;
  if (gh?.available && !gh.download) out.push(`<div class="note info row wrap" style="gap:10px">${icon("upload", 16)}<span style="flex:1"><b style="font-weight:500">${t("upd_available", { v: esc(gh.latest.version) })}</b>${notesList(gh.latest.notes) ? "" : ""}</span><a class="btn sm" href="#/settings">${t("upd_notes")}</a><button class="btn primary sm" data-action="gh-install">${t("upd_install")}</button></div>`);
  if (S.settings.safe_mode) out.push(`<div class="note warn">${t("safe_mode")}</div>`);
  else if (!S.settings.kit_downloaded && S.buddies.some((b) => b.mine.wants_backup)) out.push(`<div class="note warn row wrap"><span style="flex:1">${t("kit_missing")}</span><a class="btn sm" href="#/settings">${t("kit_download")}</a></div>`);
  if (S.error) out.push(`<div class="note bad">${t("err_syncthing")}</div>`);
  if (S.update?.rolled_back_from) out.push(`<div class="note bad">${t("rolled_back", { v: esc(S.update.rolled_back_from) })}</div>`);
  return out.join("");
}

function viewAdd() {
  const d = draft;
  return `
  <div class="stack" style="gap:16px">
    <div><h1>${t("add_title")}</h1><div class="muted" style="margin-top:4px">${t("add_sub")}</div></div>
    <ol class="steps"><li class="on"><span class="n">1</span>${t("step1")}</li><li><span class="n">2</span>${t("step2")}</li><li><span class="n">3</span>${t("step3")}</li></ol>
  </div>
  <section class="grid2">
    <div class="card stack" style="gap:14px">
      <h2>${t("your_id")}</h2>
      <div class="idbox">
        <div class="qr"><img src="/api/me/qr.svg" alt="QR: ${esc(S.me.id)}"></div>
        <div class="stack" style="flex:1;min-width:220px">
          <div class="devid mono">${esc(S.me.id)}</div>
          <div class="muted small">${t("your_id_hint")}</div>
          <div><button class="btn sm" data-action="copy-id">${t("copy")}</button></div>
        </div>
      </div>
    </div>
    <form class="box stack" data-form="add" style="gap:12px">
      <h2>${t("enter_id")}</h2>
      <label class="field">${t("buddy_id")}<input type="text" name="id" class="mono" required placeholder="XXXXXXX-XXXXXXX-…" value="${esc(d.add_id || "")}" data-draft="add_id" autocomplete="off" spellcheck="false"></label>
      <label class="field">${t("display_name")}<input type="text" name="name" required maxlength="60" value="${esc(d.add_name || "")}" data-draft="add_name"></label>
      <label class="field">${t("request_storage")}<input type="number" name="request_gb" min="1" value="${esc(d.add_gb || 500)}" data-draft="add_gb"></label>
      <button class="btn primary" type="submit">${t("send_request")}</button>
    </form>
  </section>
  <section class="grid3 small muted">
    ${[1, 2, 3].map((i) => `<div class="row" style="align-items:flex-start;gap:10px"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#12A16B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0"><path d="M20 6L9 17l-5-5"/></svg><span><b style="color:var(--text);font-weight:500">${t(`trust${i}_t`)}</b> ${t(`trust${i}`)}</span></div>`).join("")}
  </section>
  ${S.buddies.length ? `<section class="stack"><h2>${t("my_buddies")}</h2>${S.buddies.map(buddyRow).join("")}</section>` : ""}`;
}

function presetButtons(name, value, opts) {
  return `<div class="presets">${opts.map((v) => `<button type="button" data-action="preset" data-name="${name}" data-value="${v}" aria-pressed="${+value === v}">${v ? fmtGB(v) : t("storage_off")}</button>`).join("")}</div>`;
}

function pickerView() {
  const p = picker;
  const crumbs = [["", "DATA"]];
  let acc = "";
  for (const part of (p.rel || "").split("/").filter(Boolean)) { acc = acc ? `${acc}/${part}` : part; crumbs.push([acc, part]); }
  return `<div class="stack" style="gap:10px">
    <div class="tree">
      <div class="crumbs">${crumbs.map(([r, n], i) => `${i ? "<span class='muted'>/</span>" : ""}<button type="button" data-action="pick-go" data-rel="${esc(r)}">${esc(n)}</button>`).join("")}</div>
      ${(p.dirs || []).map((d) => `<div class="node"><input type="checkbox" aria-label="${esc(d.name)}" data-action="pick-toggle" data-path="${esc(d.path)}" ${p.selected.has(d.path) ? "checked" : ""}>
        <button type="button" class="linkbtn" style="flex:1;text-align:left" data-action="pick-go" data-rel="${esc(d.rel)}">${esc(d.name)}</button><span class="muted small">${d.size === null ? "" : fmtBytes(d.size)}</span></div>`).join("") || `<div class="node muted small">—</div>`}
    </div>
    <div class="row"><span class="muted small" style="flex:1">${[...p.selected].map((x) => esc(relPath(x))).join(", ")}</span><button class="btn primary sm" data-action="pick-done">${t("done")}</button></div>
  </div>`;
}

function viewRestore() {
  const rows = [];
  for (const b of S.buddies) {
    for (const f of b.folders) {
      let right;
      if (f.restore) {
        const r = f.restore;
        const pctv = r.globalBytes ? Math.floor(((r.globalBytes - r.needBytes) / r.globalBytes) * 100) : 0;
        right = r.done
          ? `<span class="pill ok">${t("restore_done", { path: esc(r.target) })}</span><button class="btn sm" data-action="restore-finish" data-id="${esc(b.id)}" data-sid="${esc(f.id)}">${t("restore_finish")}</button>`
          : `<span class="pill info">${t("restore_running", { pct: pctv })}</span>`;
      } else if (f.paused) {
        right = `<button class="btn sm" data-action="resume" data-sid="${esc(f.id)}">${t("resume")}</button><button class="btn sm" data-action="restore" data-id="${esc(b.id)}" data-sid="${esc(f.id)}">${t("restore_btn")}</button>`;
      } else {
        right = `<button class="btn sm" data-action="restore" data-id="${esc(b.id)}" data-sid="${esc(f.id)}">${t("restore_btn")}</button>`;
      }
      rows.push(`<div class="buddy">${avatar(b.name, b.id)}<div class="main"><strong style="font-weight:500">${esc(f.label)}</strong><div class="muted small mono" style="word-break:break-all">${esc(relPath(f.path))} → ${esc(b.name)}</div></div><div class="row wrap">${right}</div></div>`);
    }
  }
  return `<div><h1>${t("restore")}</h1><div class="muted" style="margin-top:4px">${t("restore_sub")}</div></div>
    ${notices()}
    <div class="note info">${t("restore_hint")}</div>
    <section class="stack">${rows.join("") || emptyBox("restore", t("nothing_restore"))}</section>`;
}

function viewSettings() {
  const s = S.settings;
  return `<h1>${t("settings")}</h1>
  ${notices()}
  <section class="grid2">
    <form class="card stack" data-form="settings" style="gap:12px">
      <label class="field">${t("nas_name")}<input type="text" name="name" maxlength="60" value="${esc(draft.set_name ?? S.me.name)}" data-draft="set_name"></label>
      <label class="field">${t("upload_limit")}<input type="number" name="upload_limit_kbps" min="0" value="${esc(draft.set_up ?? s.upload_limit_kbps)}" data-draft="set_up"></label>
      <label class="field">${t("download_limit")}<input type="number" name="download_limit_kbps" min="0" value="${esc(draft.set_down ?? s.download_limit_kbps)}" data-draft="set_down"></label>
      <div><button class="btn primary" type="submit">${t("save")}</button></div>
    </form>
    <div class="card stack" style="gap:10px">
      <h2>${t("about")}</h2>
      <div class="row"><span class="muted" style="flex:1">${t("version")}</span><span>${esc(S.me.version)}</span></div>
      <div class="row"><span class="muted" style="flex:1">${t("connectivity")}</span><span class="row" style="gap:8px"><span class="dot ${S.me.online ? "" : "off"}"></span>${t(S.me.online ? "online" : "offline")}</span></div>
      <div class="muted small">${t("your_id")}</div><div class="devid mono small">${esc(S.me.id)}</div>
    </div>
  </section>
  <section>
    <form class="box stack" data-form="password" style="gap:12px;max-width:560px">
      <div class="section-title"><div class="ic blue" style="width:32px;height:32px;border-radius:9px;display:grid;place-items:center">${icon("key", 16)}</div><h2>${t("change_pw")}</h2></div>
      <label class="field">${t("current_pw")}<input type="password" name="current" required autocomplete="current-password"></label>
      <label class="field">${t("new_pw")}<input type="password" name="new" required minlength="8" autocomplete="new-password"></label>
      <label class="field">${t("password2")}<input type="password" name="new2" required minlength="8" autocomplete="new-password"></label>
      <div class="row"><button class="btn primary" type="submit">${t("change_pw")}</button><span class="spacer"></span><button class="btn" type="button" data-action="logout">${t("logout")}</button></div>
    </form>
  </section>
  <section class="card stack" style="gap:12px">
    <div class="section-title"><div class="ic blue" style="width:32px;height:32px;border-radius:9px;display:grid;place-items:center">${icon("folder", 16)}</div><h2>${t("where_title")}</h2></div>
    <dl class="kv">
      <dt>${t("where_store")}</dt><dd class="mono" style="word-break:break-all">${esc(relPath(S.paths?.store || ""))}/<span class="muted">${esc(t("where_store_pattern"))}</span></dd>
      <dt>${t("where_restore")}</dt><dd class="mono" style="word-break:break-all">${esc(relPath(S.paths?.restore || ""))}</dd>
      <dt>${t("where_config")}</dt><dd class="mono">DATA/AppData/buddy-backup</dd>
    </dl>
    <label class="row small" style="gap:10px"><input type="checkbox" data-action="share-names" ${s.share_folder_names !== false ? "checked" : ""}>${t("share_names")}</label>
    <div class="muted small">${t("share_names_hint")}</div>
  </section>
  <section class="grid2">
    <form class="box stack" data-form="kit" style="gap:12px">
      <div class="section-title"><div class="ic amber" style="width:32px;height:32px;border-radius:9px;display:grid;place-items:center">${icon("key", 16)}</div><h2>${t("kit")}</h2></div><div class="muted small">${t("kit_text")}</div>
      <label class="field">${t("passphrase")}<input type="password" name="p1" minlength="10" required autocomplete="new-password"></label>
      <label class="field">${t("passphrase2")}<input type="password" name="p2" minlength="10" required autocomplete="new-password"></label>
      <div><button class="btn primary" type="submit">${t("kit_download")}</button></div>
    </form>
    <form class="box stack" data-form="kit-import" style="gap:12px">
      <h2>${t("kit_import")}</h2><div class="muted small">${t("kit_import_text")}</div>
      <label class="field">${t("kit_file")}<input type="file" name="file" accept=".bbkit,application/json" required></label>
      <label class="field">${t("passphrase")}<input type="password" name="passphrase" required autocomplete="off"></label>
      <div><button class="btn" type="submit">${t("kit_import")}</button></div>
    </form>
  </section>
  ${viewUpdates()}`;
}

function notesList(n) {
  const list = (n && (n[lang] || n.en)) || [];
  return list.length ? `<ul style="margin:0;padding-left:20px" class="stack small">${list.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : "";
}

function viewUpdates() {
  const u = U;
  if (!u) return "";
  const gh = u.github;
  const others = (u.releases || []).filter((r) => r.version !== u.version);
  let ghBlock = "";
  if (gh && gh.enabled) {
    const status = gh.available
      ? `<div class="note info stack" style="gap:8px"><b style="font-weight:500">${t("upd_available", { v: esc(gh.latest.version) })}</b>${notesList(gh.latest.notes) || (gh.latest.body ? `<div class="small" style="white-space:pre-line">${esc(gh.latest.body)}</div>` : "")}<div><button class="btn primary sm" data-action="gh-install">${icon("upload", 16)}${t("upd_install")}</button></div></div>`
      : gh.error ? `<div class="note bad">${t(gh.error)}</div>`
      : `<div class="row small" style="gap:8px"><span class="pill ok">${t("upd_uptodate")}</span><span class="muted">${gh.checked_at ? t("upd_checked", { ago: ago(gh.checked_at) }) : ""}</span></div>`;
    ghBlock = `<div class="stack" style="gap:10px">
      <div class="row wrap"><span class="muted small" style="flex:1">${t("upd_source", { repo: esc(gh.repo) })}</span><button class="btn sm" data-action="gh-check">${icon("refresh", 16)}${t("upd_check")}</button></div>
      ${status}
      <label class="row small" style="gap:10px"><input type="checkbox" data-action="auto-update" ${gh.auto_install ? "checked" : ""}>${t("upd_auto")}</label>
      <div class="muted small">${t("upd_auto_hint")}</div>
    </div>`;
  }
  return `<section class="card stack" style="gap:14px">
    <div class="section-title"><div class="ic green" style="width:32px;height:32px;border-radius:9px;display:grid;place-items:center">${icon("upload", 16)}</div><h2>${t("updates")}</h2><span class="muted small">${t("current_version")}: <b style="color:var(--text);font-weight:500">${esc(u.version)}</b>${u.date ? " · " + esc(u.date) : ""}</span></div>
    ${u.rolled_back_from ? `<div class="note bad row wrap"><span style="flex:1">${t("rolled_back", { v: esc(u.rolled_back_from) })}</span><button class="btn sm" data-action="dismiss-rollback">${t("dismiss")}</button></div>` : ""}
    ${ghBlock}
    ${u.managed ? `<details class="pending"><summary>${t("upd_manual")}</summary>
      <form class="stack" data-form="update" style="gap:10px;margin-top:10px">
        <div class="muted small">${t("update_text")}</div>
        <div class="row wrap"><label class="field" style="flex:1;min-width:220px">${t("update_file")}<input type="file" name="file" accept=".zip" required></label>
        <button class="btn" type="submit" style="align-self:flex-end">${t("update_upload")}</button></div>
      </form></details>
    ${others.length ? `<div class="stack" style="gap:8px"><div class="muted small">${t("older_versions")}</div>${others.map((r) => `<div class="row"><span style="flex:1">${esc(r.version)} <span class="muted small">${esc(r.date)}</span></span><button class="btn sm" data-action="switch-version" data-v="${esc(r.version)}">${t("switch_to", { v: esc(r.version) })}</button></div>`).join("")}</div>` : ""}
    <div class="stack" style="gap:6px"><div class="muted small">${t("upd_notes")} ${esc(u.version)}</div>${notesList(u.notes)}</div>`
      : `<div class="muted small">${t("update_dev")}</div>`}
  </section>`;
}

function viewModal() {
  if (!modal) return "";
  if (modal.type === "review") {
    const i = (S.incoming || []).find((x) => x.id === modal.id);
    if (!i) { modal = null; return ""; }
    const g = +(draft.review_grant ?? 500);
    return `<div class="modal-scrim" data-action="modal-close-bg"><section class="modal" role="dialog" aria-modal="true" aria-labelledby="mt">
      <div class="row">${avatar(i.name, i.id, "lg")}
        <div style="flex:1"><div class="muted small">${t("req_new")}</div><h1 id="mt" style="font-size:20px">${t("req_title", { name: esc(i.name) })}</h1></div></div>
      <div class="card"><div class="muted small">${t("buddy_id")}</div><div class="mono small" style="font-weight:500;word-break:break-all;margin-top:4px">${esc(i.id)}</div></div>
      <div class="check"><div class="t">${t("check_title")}</div>${words(i.words)}<div class="d">${t("check_text", { name: esc(i.name) })}</div></div>
      <div class="stack" style="gap:8px">
        <div class="row wrap" style="justify-content:space-between"><strong style="font-weight:500">${t("grant_q", { name: esc(i.name) })}</strong>${S.free_store_bytes ? `<span class="muted small">${t("free_here", { free: fmtBytes(S.free_store_bytes) })}</span>` : ""}</div>
        ${presetButtons("review_grant", g, [0, 250, 500, 1000])}
        <label class="field">${t("custom")} (GB)<input type="number" min="0" value="${g}" data-draft="review_grant"></label>
        <div class="muted small">${g ? t("grant_hint", { name: esc(i.name) }) : t("grant_none")}</div>
      </div>
      <div class="row" style="justify-content:flex-end;gap:10px">
        <button class="btn danger" data-action="decline" data-id="${esc(i.id)}">${t("decline")}</button>
        <button class="btn primary" data-action="accept" data-id="${esc(i.id)}">${g ? t("accept_grant", { gb: fmtGB(g) }) : t("grant_none")}</button>
      </div></section></div>`;
  }
  if (modal.type === "whatsnew") {
    return `<div class="modal-scrim" data-action="modal-close-bg"><section class="modal" role="dialog" aria-modal="true" aria-labelledby="mt">
      <h1 id="mt" style="font-size:20px">${t("whats_new", { v: esc(U.version) })}</h1>${notesList(U.notes)}
      <div class="row" style="justify-content:flex-end"><button class="btn primary" data-action="modal-close">${t("got_it")}</button></div></section></div>`;
  }
  if (modal.type === "updating") {
    return `<div class="modal-scrim"><section class="modal" role="dialog" aria-modal="true" aria-labelledby="mt"><h1 id="mt" style="font-size:18px">${t("update_running")}</h1>
      <div class="bar"><i style="width:${modal.pct || 10}%"></i></div><div class="muted small" role="status">${esc(modal.detail || "")}</div></section></div>`;
  }
  if (modal.type === "confirm") {
    return `<div class="modal-scrim" data-action="modal-close-bg"><section class="modal" role="dialog" aria-modal="true" aria-labelledby="mt">
      <h1 id="mt" style="font-size:18px">${esc(modal.text)}</h1>
      <div class="row" style="justify-content:flex-end;gap:10px"><button class="btn" data-action="modal-close">${t("cancel")}</button>
      <button class="btn primary" data-action="confirm-ok">OK</button></div></section></div>`;
  }
  return "";
}

/* ------------------------------------------------------------------ auth */
function viewAuth() {
  const a = AUTH;
  const setup = !a.configured;
  return `<div style="display:grid;place-items:center;min-height:60vh">
    <form class="card stack enter-pop" data-form="${setup ? "auth-setup" : "auth-login"}" style="gap:14px;width:min(420px,100%);padding:28px">
      <div class="section-title"><div class="ic blue" style="width:40px;height:40px;border-radius:11px;display:grid;place-items:center">${icon(setup ? "shield" : "key", 20)}</div><h1 style="font-size:20px">${t(setup ? "setup_title" : "login_title")}</h1></div>
      <div class="muted small">${t(setup ? "setup_text" : "login_text")}</div>
      <label class="field">${t(setup ? "new_pw" : "password")}<input type="password" name="password" required minlength="${setup ? 8 : 1}" autocomplete="${setup ? "new-password" : "current-password"}" autofocus></label>
      ${setup ? `<label class="field">${t("password2")}<input type="password" name="password2" required minlength="8" autocomplete="new-password"></label>` : ""}
      ${setup && a.needs_code ? `<label class="field">${t("setup_code")}<input type="text" name="code" required autocomplete="off" spellcheck="false" class="mono" style="text-transform:uppercase;letter-spacing:2px"></label><div class="muted small">${t("setup_code_hint", { file: esc(a.code_file) })}</div>` : ""}
      <button class="btn primary" type="submit">${t(setup ? "setup_btn" : "login_btn")}</button>
    </form></div>`;
}

async function checkAuth() {
  try { AUTH = await (await fetch("/api/auth", { cache: "no-store" })).json(); } catch (e) { return; }
  if (AUTH.authenticated) { AUTH = null; await refresh(true); loadUpdateInfo(); } else { S = null; render(true); }
}

/* ---------------------------------------------------------------- render */
function render(force) {
  const a = document.activeElement;
  if (!force && a && ["INPUT", "SELECT", "TEXTAREA"].includes(a.tagName) && a.type !== "checkbox") return;
  if (AUTH) {
    renderChrome();
    setHTML(document.getElementById("nav"), ""); setHTML(document.getElementById("netpill"), "");
    setHTML(document.getElementById("view"), viewAuth());
    setHTML(document.getElementById("modal"), "");
    return;
  }
  renderChrome();
  if (!S) { setHTML(document.getElementById("view"), ""); return; }
  const r = route();
  const views = { overview: viewOverview, add: viewAdd, buddies: viewAdd, buddy: () => viewBuddy(r.arg), restore: viewRestore, settings: viewSettings };
  const view = document.getElementById("view");
  const routeKey = `${r.page}/${r.arg}`;
  const html = (views[r.page] || viewOverview)();
  if (html !== view._html) {
    const before = snapshot(view);
    view.innerHTML = html;
    view._html = html;
    glide(view, before);
  }
  if (view._route !== routeKey) {
    view._route = routeKey;
    view.classList.remove("enter"); void view.offsetWidth; view.classList.add("enter");
    clearTimeout(view._enterTm); view._enterTm = setTimeout(() => view.classList.remove("enter"), 900);
  }
  const m = document.getElementById("modal");
  let mh = viewModal();
  if (modal && m._type === modal.type) mh = mh.replace('class="modal-scrim"', 'class="modal-scrim still"');
  m._type = modal ? modal.type : null;
  if (mh !== m._html) { m.innerHTML = mh; m._html = mh; }
}

/* Bars and the ring move smoothly from their old to their new value across re-renders. */
function snapshot(root) {
  const out = {};
  root.querySelectorAll("[data-k]").forEach((e) => { out[e.dataset.k] = e.dataset.k === "ring" ? e.style.getPropertyValue("--p") : e.style.width; });
  return out;
}
function glide(root, before) {
  const moves = [];
  root.querySelectorAll("[data-k]").forEach((e) => {
    const old = before[e.dataset.k];
    if (old === undefined) return;
    const ring = e.dataset.k === "ring";
    const now = ring ? e.style.getPropertyValue("--p") : e.style.width;
    if (old === now) return;
    if (ring) e.style.setProperty("--p", old); else e.style.width = old;
    moves.push([e, ring, now]);
  });
  if (!moves.length) return;
  void root.offsetWidth;
  requestAnimationFrame(() => moves.forEach(([e, ring, now]) => { if (ring) e.style.setProperty("--p", now); else e.style.width = now; }));
}

async function refresh(force) {
  if (AUTH) return;
  try { S = await api("GET", "/api/status"); } catch (e) { S = S || null; }
  render(force);
}

async function loadUpdateInfo(force = true) {
  if (AUTH) return;
  try { U = await api("GET", "/api/update"); } catch (e) { return; }
  let seen = null;
  try { seen = localStorage.getItem("bb-seen-version"); localStorage.setItem("bb-seen-version", U.version); } catch (e) {}
  if (seen && seen !== U.version && (U.notes?.[lang] || U.notes?.en || []).length && !modal) modal = { type: "whatsnew" };
  render(force);
}

async function waitForRestart(oldVersion) {
  modal = { type: "updating", pct: 20 }; render(true);
  const start = Date.now();
  await new Promise((r) => setTimeout(r, 3000));
  while (Date.now() - start < 10 * 60 * 1000) {
    try {
      const u = await (await fetch("/api/update", { cache: "no-store" })).json();
      if (u.version && u.version !== oldVersion) { location.reload(); return; }
      const d = u.github?.download;
      if (d && d.total) { modal.pct = Math.max(5, Math.min(90, (90 * d.done) / d.total)); modal.detail = t("upd_downloading", { v: esc(d.version), done: fmtBytes(d.done), total: fmtBytes(d.total) }); render(true); await new Promise((r) => setTimeout(r, 700)); continue; }
      if (u.github?.error && !d && Date.now() - start > 4000) { modal = null; render(true); toast(t(u.github.error)); return; }
    } catch (e) { /* restarting */ }
    try {
      const st = await fetch("/setup-status", { cache: "no-store" });
      if (st.ok) { const j = await st.json(); modal.detail = [t("setup_" + j.step), j.detail].filter(Boolean).join(" · "); }
    } catch (e) { /* app restarting */ }
    modal.pct = Math.min(95, (modal.pct || 20) + 5); render(true);
    await new Promise((r) => setTimeout(r, 2500));
  }
  location.reload();
}

/* ---------------------------------------------------------------- events */
function confirmBox(text) { return new Promise((res) => { modal = { type: "confirm", text, res }; render(true); }); }

async function loadPicker(rel) {
  const res = await api("GET", "/api/fs?path=" + encodeURIComponent(rel || ""));
  picker.rel = res.rel; picker.dirs = res.dirs; render(true);
}

document.addEventListener("input", (e) => {
  const el = e.target;
  if (el.dataset.draft) {
    draft[el.dataset.draft] = el.type === "checkbox" ? el.checked : el.value;
    if (el.type === "range") {
      const v = document.getElementById("quota-val"); const bar = document.getElementById("quota-bar");
      if (v) v.textContent = fmtGB(+el.value);
      if (bar) bar.style.width = `${(+el.value / +el.max) * 100}%`;
    } else if (el.type === "checkbox" || el.tagName === "SELECT") render(true);
  }
});
document.addEventListener("change", (e) => { if (e.target.type === "range") { e.target.blur(); render(true); } });

document.addEventListener("submit", async (e) => {
  const f = e.target; const kind = f.dataset.form; if (!kind) return;
  e.preventDefault();
  const fd = new FormData(f);
  try {
    if (kind === "auth-login") {
      await api("POST", "/api/auth/login", { password: fd.get("password") }); AUTH = null; await refresh(true); loadUpdateInfo(); return;
    } else if (kind === "auth-setup") {
      if (fd.get("password") !== fd.get("password2")) return toast(t("mismatch"));
      await api("POST", "/api/auth/setup", { password: fd.get("password"), code: fd.get("code") || "" }); AUTH = null; await refresh(true); loadUpdateInfo(); return;
    } else if (kind === "password") {
      if (fd.get("new") !== fd.get("new2")) return toast(t("mismatch"));
      await api("POST", "/api/password", { current: fd.get("current"), new: fd.get("new") }); f.reset(); toast(t("pw_changed")); return;
    } else if (kind === "add") {
      const r = await api("POST", "/api/buddies", { id: fd.get("id"), name: fd.get("name"), request_gb: +fd.get("request_gb") });
      delete draft.add_id; delete draft.add_name; delete draft.add_gb;
      await refresh(true); location.hash = "#/buddy/" + encodeURIComponent(r.id);
    } else if (kind === "settings") {
      await api("POST", "/api/settings", { name: fd.get("name"), upload_limit_kbps: +fd.get("upload_limit_kbps"), download_limit_kbps: +fd.get("download_limit_kbps") });
      delete draft.set_name; delete draft.set_up; delete draft.set_down; toast(t("saved")); refresh(true);
    } else if (kind === "kit") {
      if (fd.get("p1") !== fd.get("p2")) return toast(t("mismatch"));
      const r = await api("POST", "/api/kit", { passphrase: fd.get("p1") });
      const blob = await r.blob();
      const name = (r.headers.get("content-disposition") || "").match(/filename="([^"]+)"/)?.[1] || "buddy-backup.bbkit";
      const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; a.click();
      f.reset(); refresh(true);
    } else if (kind === "update") {
      const old = U?.version;
      await api("POST", "/api/update", fd); f.reset(); await waitForRestart(old);
    } else if (kind === "kit-import") {
      await api("POST", "/api/kit/import", fd); f.reset(); toast(t("kit_imported")); refresh(true);
    }
  } catch (err) { fail(err); }
});

document.addEventListener("click", async (e) => {
  const el = e.target.closest("[data-action]");
  if (el && /^save-|pick-done/.test(el.dataset.action)) setTimeout(() => flash(el), 0);
  if (!el) {
    if (renderChrome.langOpen && !e.target.closest("#lang")) { renderChrome.langOpen = false; renderChrome(); }
    return;
  }
  const act = el.dataset.action; const id = el.dataset.id;
  try {
    switch (act) {
      case "lang-toggle": renderChrome.langOpen = !renderChrome.langOpen; renderChrome(); break;
      case "lang-set": lang = el.dataset.lang; try { localStorage.setItem("bb-lang", lang); } catch (x) {} renderChrome.langOpen = false; render(true); break;
      case "copy-id": toast(t((await copyText(S.me.id)) ? "copied" : "copy_failed")); break;
      case "review": modal = { type: "review", id }; draft.review_grant = 500; render(true); break;
      case "modal-close": if (modal?.res) modal.res(false); modal = null; render(true); break;
      case "modal-close-bg": if (e.target === el) { if (modal?.res) modal.res(false); modal = null; render(true); } break;
      case "confirm-ok": { const r = modal.res; modal = null; render(true); r(true); break; }
      case "preset": draft[el.dataset.name] = el.dataset.value; render(true); break;
      case "accept": await api("POST", `/api/incoming/${encodeURIComponent(id)}/accept`, { grant_gb: +(draft.review_grant ?? 500) }); modal = null; await refresh(true); break;
      case "decline": await api("POST", `/api/incoming/${encodeURIComponent(id)}/decline`); modal = null; await refresh(true); break;
      case "pick": { const b = buddy(id); picker = { buddy: id, rel: "", dirs: [], selected: new Set(b.folders.map((f) => f.path)) }; await loadPicker(""); break; }
      case "pick-go": await loadPicker(el.dataset.rel); break;
      case "pick-toggle": { const p = el.dataset.path; picker.selected.has(p) ? picker.selected.delete(p) : picker.selected.add(p); break; }
      case "pick-done": await api("PATCH", `/api/buddies/${encodeURIComponent(picker.buddy)}`, { sources: [...picker.selected] }); picker = null; toast(t("saved")); await refresh(true); break;
      case "save-backup": {
        const b = buddy(id); const k = (n) => `${id}:${n}`;
        const body = { keep_days: +(draft[k("keep")] ?? b.mine.keep_days) };
        if (draft[k("use")] !== undefined) body.use_gb = +draft[k("use")];
        await api("PATCH", `/api/buddies/${encodeURIComponent(id)}`, body); delete draft[k("use")]; delete draft[k("keep")]; toast(t("saved")); await refresh(true); break;
      }
      case "save-grant": { const k = `${id}:grant`; if (draft[k] === undefined) break; await api("PATCH", `/api/buddies/${encodeURIComponent(id)}`, { grant_gb: +draft[k] }); delete draft[k]; toast(t("saved")); await refresh(true); break; }
      case "remove": {
        const b = buddy(id); if (!(await confirmBox(t("remove_q", { name: b.name })))) break;
        await api("DELETE", `/api/buddies/${encodeURIComponent(id)}?delete_data=${draft[id + ":deldata"] ? "true" : "false"}`);
        location.hash = "#/overview"; await refresh(true); break;
      }
      case "restore": await api("POST", `/api/buddies/${encodeURIComponent(id)}/restore/${encodeURIComponent(el.dataset.sid)}`); await refresh(true); break;
      case "restore-finish": await api("POST", `/api/buddies/${encodeURIComponent(id)}/restore/${encodeURIComponent(el.dataset.sid)}/finish`); await refresh(true); break;
      case "switch-version": { const v = el.dataset.v; if (!(await confirmBox(t("switch_q", { v })))) break; const old = U?.version; await api("POST", "/api/update/switch", { version: v }); await waitForRestart(old); break; }
      case "dismiss-rollback": await api("POST", "/api/update/dismiss"); await loadUpdateInfo(); await refresh(true); break;
      case "share-names": await api("POST", "/api/settings", { share_folder_names: el.checked }); toast(t("saved")); await refresh(true); break;
      case "gh-check": U = { ...U, github: await api("POST", "/api/update/check") }; render(true); break;
      case "gh-install": { const old = U?.version; await api("POST", "/api/update/github"); await waitForRestart(old); break; }
      case "auto-update": await api("POST", "/api/settings", { auto_update: el.checked }); await loadUpdateInfo(); break;
      case "logout": await api("POST", "/api/auth/logout"); AUTH = null; checkAuth(); break;
      case "reconnect": await api("POST", `/api/buddies/${encodeURIComponent(id)}/reconnect`); toast(t("retrying")); setTimeout(() => refresh(true), 2500); break;
      case "resume": if (!(await confirmBox(t("resume_q")))) break; await api("POST", `/api/sources/${encodeURIComponent(el.dataset.sid)}/resume`); await refresh(true); break;
    }
  } catch (err) { fail(err); }
});

document.getElementById("theme").addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem("bb-theme", next); } catch (x) {}
  renderChrome();
  const th = document.getElementById("theme"); th.classList.add("spin"); setTimeout(() => th.classList.remove("spin"), 520);
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    if (modal && modal.type === "updating") return;
    if (modal) { if (modal.res) modal.res(false); modal = null; render(true); }
    else if (renderChrome.langOpen) { renderChrome.langOpen = false; renderChrome(); }
  }
});
window.addEventListener("hashchange", () => { picker = null; render(true); window.scrollTo(0, 0); });

checkAuth();
setInterval(() => refresh(false), 3000);
setInterval(() => { if (!modal) loadUpdateInfo(false); }, 60000);
