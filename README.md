## Introduction
A vulnerable note app.
Users can sign-up/login, then create notes. Also they can share their notes with others(without logging-in) if it's public.


## Installation
pip install django
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
# open http://127.0.0.1:8000/  (/admin/ exists)

## Requirement
Django==6.1.3

## Report
In general, security problems happen when the service trusts something which should not be trusted.
I implemented 5 intentional flaws depending on the OWASP 2017 list, and the solutions to them in the comment.


---------------------------------------------------------------------------------
Source: T10 OWASP Top 10 Application Security Risks – 2017(https://wiki.owasp.org/images/9/97/OWASP-Top-10-2017-en.pdf#page=13)

---------------------------------------------------------------------------------

FLAW 1: A5.2017 – Broken Access Control
LINK: [notes/views.py](https://github.com/daisukeabe32/notesec/blob/main/notes/views.py#L16-L21)

@PROBLEM
detail() returns notes only by params in URLs, so they are not checking whether the one who is accessing is the owner of the note nor whether the note is public.
As a result, anyone can access any notes by URLs.

@HOW TO ATTACK
An attacker can access any kind of notes if one knows the id of the note, or one can just try to access as many notes as possible by setting random id in the param.
An example is in the screenshot: by setting "note/5" at the end of the URL, an attacker can see the content of the note.

@HOW TO FIX
- When showing the note, check whether the owner of the note is the one who is accessing and whether it's public.
- Return render(~) only if the note is public or if the current user owns it. Reject other possible dubious accesses by "raise Http404"



---------------------------------------------------------------------------------------------------------------------------------

FLAW 2: A1.2017 – SQL Injection
LINK: [notes/views.py](https://github.com/daisukeabe32/notesec/blob/main/notes/views.py#L28-L32)

@PROBLEM
The app is opening its window to db for everyone, which is serious defect of the app as db is the core of the data in the app and it's like exposing your sensitive heart out of your shell. The engineer who built the app might intend that param q can work as a param properly if one sets as "LIKE '%" + q + "%'")".
However, it misses the possibility of inputs starting with ' closing the opened quotation immediately, commenting out the last part by -- dismissing the %'.

@HOW TO ATTACK
As I reported in the @PROBLEM, one can immediately shut off the opened quotation mark, and write SQL as they want, and comment out the unquote mark.
(Example: ' UNION SELECT id, username || ' | ' || password, 'x', 1, 1 FROM auth_user --)
In this example, user data which should not be exposed to random users will be revealed. This case, the password is hashed, so an attacker cannot decipher easily, but it is not the center of the problem. Unexpected input itself and vulnerability to them is the serious issue, and an attacker can exploit it.

@HOW TO FIX
Make this problematic part parameterized query so that the input cannot access to the SQL syntax. Input should be restricted in the form as it's expected, and we should not give anyone the chance of exploiting a form in an unexpected way. 

In detail: put a %s placeholder in the SQL query and handle the search pattern as a separate parameter, for example: ['%' + q + '%']. Changing this way, we can avoid joining the user's input sentence directly into the SQL query.



---------------------------------------------------------------------------------------------------------------------------------



FLAW 3: A7.2017 – Cross-Site Scripting (XSS)
LINK: [notes/templates/notes/detail.html](https://github.com/daisukeabe32/notesec/blob/main/notes/templates/notes/detail.html#L3-L7)

@PROBLEM
detail.html is showing the body by {{ note.body|safe }}. This is a simple and intentional flaw. Django has a built-in immune system for preventing XSS, but I intentionally turned it off by adding |safe at the end of note.body.
This lets the value as safe HTML and bypasses Django's normal auto-escaping. Because of |safe, HTML and especially JavaScript in it with <script></script> tag literally regards the statement in the body as "safe" so they let them run without asking "might it be unsafe?". This is the clear example of unfavorable trust in buiding an app. 

@HOW TO ATTACK
An attacker can save malicious JavaScript in the body of a note. This time, I set a script that displays an alert, so one might argue that it's not a big problem at all. However, JS can do many things more than just raising an alert as known. A harmful example is to send sensitive information (e.g. cookies, session data) out of the site.
Also, the simpleness is the key of the issue. Only visiting the page is enough to run the intended JS, so an attacker can easily trap users by any means like sending URLs to users directly or setting fake link in a website. 

@HOW TO FIX
Remove the |safe filter and display the value as {{ note.body }}.
Django's default auto-escaping will convert special HTML characters, such as < and >, so the browser displays the script as text instead of running it.



---------------------------------------------------------------------------------------------------------------------------------



FLAW 4: A6.2017 – Security Misconfiguration
LINK: [config/settings.py](https://github.com/daisukeabe32/notesec/blob/main/config/settings.py#L27-L32)

@PROBLEM
This is leaking of information. The application runs with DEBUG=True in settings.py. Debug mode is, as its name shows, for debugging, and for that purpose it shows too much detailed information for random users. As we can see in the screenshot, from Traceback to Metadata, so it can possibly used for reconnaissance. 
The problem from this is not as direct as others above. However, even a strongest army can be defeated sooner or later if they are always sharing detailed information of itself to their opponents. 

@HOW TO ATTACK
An attacker can request a page such as /note/999/ to raise DoesNotExist error intentionally. As we can see in the screenshot, "Django Version:	6.1.3" is desplayed clearly, so the attacker can search for the vulnerability of this framework version by searching, for example, CVE.
By specifying known vulnerabilities, the attack can be more acute and precise.

@HOW TO FIX
In production, set DEBUG=False and set ALLOWED_HOSTS to the real host name of the site(as it's required when DEBUG=false).
Also, the general lesson from here is the importance of paying attention of the possible leakage of information. The case above is just one of the example of exploiting the loose management of environmental information, and skillful hackers can take advantage of it in far more unexpected ways, so a builder should not expose the information as much as possible in the first place.



---------------------------------------------------------------------------------------------------------------------------------



FLAW 5: A2.2017 – Broken Authentication
LINK: [config/settings.py](https://github.com/daisukeabe32/notesec/blob/main/config/settings.py#L91-L108)

@PROBLEM
In settings.py, the password strength check is turned off, so that any kind of weak password (e.g. "0000", "password") is allowed. Same as in FLAW3, it is an intentional vulnerability by turning off Django's automated immune system. One might argue that this is just a problem of a user who is not cautious, but actually it can be a more serious issue combined with other parts.

@HOW TO ATTACK
An attacker does not target one careless user; they possibly try automated attack against whole login system. As no PW policy is installed, some accounts will fall. An attacker, then, can post some content with <script> as in FLAW3. When admin accidentally opened the content, the whole system can be hacked without the asmin password being touched.
What this shows is that the border of the strength affects the whole system, so a builder should guarantee the strength by system, not by users' choices.

@HOW TO FIX
Re-activate AUTH_PASSWORD_VALIDATORS by AUTH_PASSWORD_VALIDATORS = [~]