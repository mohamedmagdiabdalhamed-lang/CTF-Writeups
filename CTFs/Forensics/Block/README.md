# TryHackMe — Block (DFIR / SMB Traffic Analysis)

**Category:** Digital Forensics / Network Forensics
**Room:** [Block](https://tryhackme.com/room/blockroom)

## Scenario

> One of your junior system administrators forgot to deactivate two accounts from a pair of recently fired employees.
> We believe these employees used the credentials they were given in order to access some of the many private files on our server, but we need concrete proof.
> The junior system administrator only has a small network capture of the incident and a memory dump of the Local Security Authority Subsystem Service (LSASS) process.

We're given an `evidence.zip` containing:

- `traffic.pcapng` — a network capture of SMB traffic between a client and the file server.
- `lsass.DMP` — a memory dump of the LSASS process from the server.

The goal is to identify two users who connected to the SMB share, recover their credentials from the LSASS dump, use those credentials to decrypt the (encrypted) SMB3 traffic in Wireshark, and pull out the file each user accessed.

![Task description](images/01-task-description.jpg)

## Tools used

- **Wireshark** — to read the `.pcapng` capture and decrypt SMB3 traffic.
- **pypykatz** — a pure-Python re-implementation of Mimikatz, used to parse the LSASS minidump on Linux and extract NTLM hashes / Kerberos keys.
- **Hashes.com** — an online hash-cracking service, used to crack one of the recovered NT hashes back into a plaintext password.
- **DB Browser for SQLite** — used to open and search the exfiltrated `.csv` client files.

## General approach

1. Open `traffic.pcapng` in Wireshark and filter on `ntlmssp` to find which usernames authenticated to the SMB server, and in what order.
2. Run `pypykatz` against `lsass.DMP` to pull each user's NT hash (and Kerberos keys) out of memory.
3. Build a Kerberos **keytab** file from the recovered keys and load it into Wireshark so it can transparently decrypt the SMB3 traffic for each session.
4. Re-read the now-decrypted `smb2` traffic to see exactly which file each user pulled from the share, then export that file with Wireshark's **Export Objects** feature.
5. Open the exported CSV files to find the flag planted next to each user's row.

---

## User 1 — `mrealman`

### 1. Identify the username from the capture

Open `traffic.pcapng` in Wireshark and apply the display filter:

```
ntlmssp
```

This filters down to just the NTLM authentication packets. Expanding **NTLM Secure Service Provider → NTLMSSP_AUTH** on the first authentication exchange shows the `User name` field — this is our first user.

![Wireshark filtered on ntlmssp](images/02-wireshark-ntlmssp-filter.jpg)

**Answer — Username 1:** `mrealman`

### 2. Recover the password from the LSASS dump

With the username known, the next step is pulling credentials for that account out of the LSASS memory dump using `pypykatz`:

```bash
pypykatz lsa minidump lsass.DMP
```

In the output, under the `mrealman` logon session, the `Kerberos` block lists the **NT hash** alongside the AES128/AES256 Kerberos keys:

![pypykatz output for mrealman](images/03-pypykatz-user1-mrealman.jpg)

NT hash recovered:

```
1f9175a516211660c7a8143b0f36ab44
```

That hash isn't the password itself, so it needs to be cracked. Pasting it into an online hash-identification/cracking tool (Hashes.com) returns a match:

![Submitting the NT hash to Hashes.com](images/04-hashescom-input.jpg)

![Cracked result](images/05-hashescom-cracked.jpg)

**Answer — Password for `mrealman`:** `Blockbuster1`

### 3. Decrypt the SMB traffic and find the accessed file

Having the account's Kerberos key means the corresponding session traffic in the packet capture can be decrypted. Build a keytab file containing the recovered key(s), then in Wireshark:

- **Edit → Preferences → Protocols → KRB5**
- Set **Keytab file** to the generated keytab
- Enable **"Try to decrypt Kerberos blobs"**
- Click **OK**

Then change the display filter from `ntlmssp` to:

```
smb2
```

The `Info` column now shows **"Decrypted SMB3"** instead of "Encrypted SMB3". Following `mrealman`'s session shows a `Create Request` / `Read Response` for a specific file:

![Decrypted SMB2 traffic for mrealman's session](images/06-smb2-decrypted-user1.jpg)

The file requested was `clients156.csv`. This file (and its sibling for the second user) can be pulled out of the capture entirely using **File → Export Objects → SMB…**, selecting the file, and saving it to disk.

Opening the exported `clients156.csv`, the `password` column contains a row with the flag in place of a password:

![Flag inside clients156.csv](images/07-flag-user1-csv.jpg)

**Answer — Flag for user 1:** `THM{SmB_DeCrypTing_who_Could_Have_Th0ughT}`

---

## User 2 — `eshellstrop`

### 1. Identify the username from the capture

Continuing through the `ntlmssp`-filtered packets in the same capture, the second `NTLMSSP_AUTH` request belongs to a different account:

**Answer — Username 2:** `eshellstrop`

### 2. Recover the hash from the LSASS dump

Back in the `pypykatz` output against `lsass.DMP`, the `eshellstrop` logon session shows its own NT hash and Kerberos keys:

![pypykatz output for eshellstrop](images/08-pypykatz-user2-eshellstrop.jpg)

**Answer — Hash for `eshellstrop`:** `3f29138a04aadc19214e9c04028bf381`

> Unlike the first account, this hash didn't come back as crackable — for this question the room only asks for the hash itself, not the plaintext password.

### 3. Decrypt the SMB traffic and find the accessed file

With both users' keys added to the keytab, Wireshark can decrypt `eshellstrop`'s SMB3 session the same way as before. Filtering on `smb2` and following this user's session shows the specific file this account pulled from the share:

![Decrypted SMB2 traffic for eshellstrop's session](images/09-smb2-decrypted-user2.jpg)

The file requested was `clients978.csv`. Exporting it the same way (**File → Export Objects → SMB…**) and opening it in a text/CSV viewer shows the flag sitting in the `password` field:

![Flag inside clients978.csv](images/10-flag-user2-csv.jpg)

**Answer — Flag for user 2:** `THM{No_PasSw0Rd?_No_Pr0bl3m}`

---

## Key takeaways

- NTLM authentication exchanges in a capture reveal usernames in cleartext inside the `NTLMSSP_AUTH` message, even when the session itself is encrypted.
- An LSASS memory dump is enough to recover NT hashes and Kerberos keys for every account that has an active (or recently active) logon session on that host — this is exactly what tools like Mimikatz / pypykatz are built for.
- Wireshark can decrypt Kerberos-protected SMB3 traffic on the fly if it's handed the right long-term key via a keytab file — no need to crack anything just to read the traffic.
- Cracking an NT hash (e.g. via an online hash database) is only needed if you want the human-readable *password*; decrypting the traffic itself only requires the key material pypykatz already extracts.
- Reused/weak passwords (`Blockbuster1`) are exactly why disabling former employees' accounts immediately matters — the credentials here were still valid long after the staff were "recently fired".

## Disclaimer

This write-up documents a legitimate TryHackMe training exercise and is intended for educational purposes. All credentials and hashes shown belong to an intentionally vulnerable lab environment built for this room.
