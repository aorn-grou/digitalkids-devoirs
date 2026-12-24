"""Crée des codes d'invitation pour de nouveaux profs (à usage unique).
Usage : python3 outils/inviter.py info anglais   → un code pour un prof d'informatique et un pour un prof d'anglais."""
import os, sqlite3, sys
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ICI)
import app as A  # crée les tables si besoin

con = sqlite3.connect(A.BASE)
for m in sys.argv[1:] or ["info"]:
    if m not in A.MATIERES:
        print("Matière inconnue :", m, "(info ou anglais)")
        continue
    print(f"{A.MATIERES[m]} : {A.nouvelle_invitation(con, m)}")
print("Lien : https://digitalkidsanjanahary.pythonanywhere.com/animateur/invitation")
