# PART JSON WEB TOKENS

# TASK 1: Token Appreciation
# import jwt

# JSON Web Tokens (JWTs):
# token = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJmbGFnIjoiY3J5cHRve2p3dF9jb250ZW50c19jYW5fYmVfZWFzaWx5X3ZpZXdlZH0iLCJ1c2VyIjoiQ3J5cHRvIE1jSGFjayIsImV4cCI6MjAwNTAzMzQ5M30.shKSmZfgGVvd2OSB2CGezzJ3N6WAULo3w9zCl_T47KQ"
# payload = jwt.decode(token, options={"verify_signature": False})
# print(payload)
# {'flag': 'crypto{jwt_contents_can_be_easily_viewed}', 'user': 'Crypto McHack', 'exp': 2005033493}




# TASK 2: JWT Sessions
# fetch("/", { headers: { Authorization: "Bearer test.jwt.token" } })

# Request
# GET / HTTP/1.1
# Accept: */*
# Accept-Encoding: gzip, deflate, br, zstd
# Accept-Language: en-GB,en;q=0.9
# Authorization: Bearer test.jwt.token
# Connection: keep-alive
# Cookie: session=eyJfY***
# Priority: u=3, i
# Referer: https://cryptohack.org/courses/
# Sec-Fetch-Dest: empty
# Sec-Fetch-Mode: cors
# Sec-Fetch-Site: same-origin
# User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.6.2 Safari/605.1.15

# Answer: Authorization



# TASK 3: No Way JOSE
# import base64
# import json

# def b64url(data: bytes) -> str:
#     return base64.urlsafe_b64encode(data).rstrip(b'=').decode()

# header = {"typ": "JWT", "alg": "none"}
# payload = {"username": "admin", "admin": True}

# token = b64url(json.dumps(header, separators=(',', ':')).encode()) + "." + \
#         b64url(json.dumps(payload, separators=(',', ':')).encode()) + "."

# print(token)
# crypto{The_Cryptographic_Doom_Principle}



# TASK 4: JWT Secrets
# Komentarz w kodzie: SECRET_KEY = ? # TODO: PyJWT readme key, change later
# Deweloper zostawił przykładowy klucz z dokumentacji (README) biblioteki PyJWT
# i zapomniał go zmienić. Przykład z README:
#   encoded = jwt.encode({"some": "payload"}, "secret", algorithm="HS256")
# Czyli domyślny klucz to: "secret"

# import jwt

# token = jwt.encode( {"username": "admin", "admin": True}, "secret", algorithm="HS256" )
# print(token)
# eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6ImFkbWluIiwiYWRtaW4iOnRydWV9.Mozu0MUZmsKUz3aAqi6REcuPETl4CncofpoBDqtDh-c
# crypto{jwt_secret_keys_must_be_protected}




# TASK 5: RSA or HMAC?
# Serwer akceptuje dwa algorytmy naraz z tym samym kluczem:
#   jwt.decode(token, PUBLIC_KEY, algorithms=['HS256', 'RS256'])
# RS256 to podpis asymetryczny (weryfikacja kluczem publicznym, podpisanie - prywatnym).
# HS256 to HMAC - ten sam klucz służy i do podpisu, i do weryfikacji.
# Klucz publiczny nie jest tajny (endpoint GET_PUBKEY go zwraca), więc można
# podpisać własny token algorytmem HS256, używając bajtów klucza publicznego
# jako sekretu HMAC. Serwer zobaczy "alg": "HS256" i potraktuje PUBLIC_KEY
# jak zwykły klucz HMAC.
# PyJWT > 1.5.0 blokuje tworzenie takiego tokenu przez jwt.encode(..., algorithm="HS256"),
# gdy klucz wygląda jak PEM - dlatego liczymy HMAC ręcznie, bez PyJWT.

import base64
import hashlib
import hmac
import json

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode()

PUBLIC_KEY = b"""-----BEGIN RSA PUBLIC KEY-----\nMIIBCgKCAQEAvoOtsfF5Gtkr2Swy0xzuUp5J3w8bJY5oF7TgDrkAhg1sFUEaCMlR\nYltE8jobFTyPo5cciBHD7huZVHLtRqdhkmPD4FSlKaaX2DfzqyiZaPhZZT62w7Hi\ngJlwG7M0xTUljQ6WBiIFW9By3amqYxyR2rOq8Y68ewN000VSFXy7FZjQ/CDA3wSl\nQ4KI40YEHBNeCl6QWXWxBb8AvHo4lkJ5zZyNje+uxq8St1WlZ8/5v55eavshcfD1\n0NSHaYIIilh9yic/xK4t20qvyZKe6Gpdw6vTyefw4+Hhp1gROwOrIa0X0alVepg9\nJddv6V/d/qjDRzpJIop9DSB8qcF1X23pkQIDAQAB\n-----END RSA PUBLIC KEY-----\n"""

header = {"typ": "JWT", "alg": "HS256"}
payload = {"username": "admin", "admin": True}

signing_input = (
    b64url(json.dumps(header, separators=(',', ':')).encode()) + "." +
    b64url(json.dumps(payload, separators=(',', ':')).encode())
)

signature = hmac.new(PUBLIC_KEY, signing_input.encode(), hashlib.sha256).digest()

token = signing_input + "." + b64url(signature)
print(token)
# crypto{Doom_Principle_Strikes_Again}



# TASK 6: JSON w JSON
# create_session buduje JSON przez sklejanie tekstu, bez escapowania username:
#   body = '{"admin": "False", "username": "' + str(username) + '"}'
#   encoded = jwt.encode(json.loads(body), SECRET_KEY, algorithm='HS256')
# Cudzysłów w username pozwala wyjść z pola "username" i dopisać własny
# klucz "admin". json.loads przy zduplikowanym kluczu zachowuje OSTATNIĄ
# wartość, więc nasz drugi "admin" nadpisuje pierwszy.
# Sprawdzenie w authorise porównuje string, nie bool:
#   if "admin" in decoded and decoded["admin"] == "True":
# więc trzeba wstrzyknąć "admin": "True" (string, nie True/bool).

# Krok 1: wywołaj CREATE_SESSION(USERNAME) z username:
#   x", "admin": "True
# co daje body:
#   {"admin": "False", "username": "x", "admin": "True"}
# po json.loads: {"admin": "True", "username": "x"}  -> przechodzi warunek

# Krok 2: skopiuj zwrócony "session" i wklej w AUTHORISE(TOKEN)

# crypto{a_token_for_a_string_but_not_a_boolean}




# TASK 7:




# TASK 8:  Secure Protocols
# 15



# TASK 9: Sharks on the Wire
# Let's Encrypt




# TASK 10: TLS Handshake
# 67c6bf8ffda56fcb359fba7f0149f85422223cf021ab1a0af701de5dd2091498




# TASK 11: Sayig Hello 
# curl -v --tlsv1.2 --tls-max 1.2 https://tls1.cryptohack.org
# ECDHE-RSA-AES256-GCM-SHA384




# TASK 12: Decrypting TLS1.2
# Musisz wczytać klucz prywatny serwera do Wiresharka, żeby odszyfrował połączenie. Wtedy w odszyfrowanym strumieniu HTTP/2 zobaczysz flagę.

# To działa, bo zestaw AES256-GCM-SHA384 używa RSA do wymiany kluczy. Klient wysyła premaster secret zaszyfrowany kluczem publicznym serwera, a Ty masz odpowiadający mu klucz prywatny. Dzięki temu Wireshark sam odtworzy klucz sesji.

# Kroki w Wiresharku

# 1. Otwórz tls2.cryptohack.org.pcapng (File → Open).
# 2. Otwórz ustawienia: Wireshark → Preferences (Cmd+,).
# 3. Przejdź do Protocols → TLS.
# 4. Obok RSA keys list kliknij Edit….
# 5. Kliknij + i w polu Key File wskaż privkey.pem. Pozostałe pola (IP, port, protokół) zostaw bez zmian, jak mówi zadanie.
# 6. Zatwierdź przez OK. Wireshark przeładuje przechwycenie.

# Szukanie flagi

# - W liście pakietów powinny pojawić się teraz rozpoznane ramki HTTP2, np. HEADERS, DATA.
# - Kliknij pakiet DATA i w dolnym panelu rozwiń HyperText Transfer Protocol 2 → Stream → DATA. Flaga będzie tam w treści odpowiedzi.
# - Możesz też wpisać w pasku filtra http2 i przejrzeć wyniki.
# - Przydatna jest też zakładka Decrypted TLS pod panelem z bajtami.
# - Całą rozmowę zobaczysz w oknie, które otwiera Analyze → Follow → HTTP/2 Stream (jeśli jest dostępne w Twojej wersji).
# crypto{weaknesses_of_non_ephemeral_key_exchange}





# TASK 13: Decrypting TLS 1.3
# zamiast klucza RSA wczytujesz plik keylog (keylogfile.txt). 
# W TLS 1.3 nie da się użyć klucza prywatnego serwera, bo klucze sesji 
# powstają z efemerycznego Diffiego-Hellmana. Plik keylog zawiera sekrety, 
# z których Wireshark je odtworzy.

# Kroki
# 1. Otwórz tls3.cryptohack.org.pcapng w Wiresharku.
# 2. Otwórz Wireshark → Preferencje… (Cmd+,) → po lewej rozwiń Protocols → kliknij TLS. Możesz też kliknąć prawym przyciskiem pakiet TLS → Protocol Preferences → Transport Layer Security.
# 3. Znajdź pole (Pre)-Master-Secret log filename.
# 4. Kliknij Browse… i wskaż keylogfile.txt.
# 5. Zatwierdź przez OK. Wireshark przeładuje przechwycenie.

# Jak znaleźć flagę
# Tak samo jak poprzednio: pakiety z Application Data powinny zamienić się w HTTP2. 
# Znajdź pakiet DATA z odpowiedzią serwera i kliknij zakładkę Decrypted … 
# pod panelem z bajtami. Możesz też użyć prawego przycisku → Follow → HTTP/2 Stream albo wpisać w filtrze http2.
# crypto{export_SSLKEYLOGFILE}


# Różnica względem poprzedniego zadania

# Co wczytujesz
# TLS 1.2 (zadanie z RSA): privkey.pem w RSA
#   keys list
# TLS 1.3 (to zadanie): keylogfile.txt w
#   (Pre)-Master-Secret log filename
# ────────────────────────────────────────
# Dlaczego
# TLS 1.2 (zadanie z RSA): klucz serwera
#   odszyfrowuje premaster secret
# TLS 1.3 (to zadanie): klucz serwera nie
#   wystarcza, potrzebne są sekrety DH





# TASK 14: Authenticated Handshake
# python lab3/client_finished.py.
# b51d7b5fb12aa3d692140d8f1f80732610e99411ca0f6d928b0f60570cbc778e672457a729d7cf3b58bc174f00dc5d30

# Wynik pochodzi z uruchomienia client_finished.py po wypełnieniu luk. 
# Zestaw szyfrów z ServerHello to 0x1302 (TLS_AES_256_GCM_SHA384), 
# więc używany jest SHA-384. Dlatego wynik ma 48 bajtów (96 znaków hex).

# Co zrobiłam
# - Z pcapa wyciągnęłam ClientHello i ServerHello. EncryptedExtensions, Certificate, CertificateVerify i Finished serwera były zaszyfrowane, więc odszyfrowałam je kluczem z SERVER_HANDSHAKE_TRAFFIC_SECRET z keylogfile.txt.
# - Wypełniłam w lab3/client_finished.py wszystkie ?: sześć wiadomości handshake i CLIENT_HANDSHAKE_TRAFFIC_SECRET. Reszty skryptu nie zmieniałam.
# - Do wyciągnięcia wiadomości użyłam własnego skryptu pomocniczego w katalogu tymczasowym. Nie ma go w repozytorium.
