#!/usr/bin/python3

########################################################################
#                                                                      #
# i18n.py                                                              #
#                                                                      #
# Internationalization support for the cubic-clean integration.        #
#                                                                      #
# Uses a dedicated gettext domain ("cubic-clean") so the added         #
# strings can be translated without touching the upstream Cubic        #
# translation files. English is the source language: untranslated     #
# strings are shown as written in the code.                            #
#                                                                      #
# Translations are compiled at package build time into                #
# /usr/share/locale/<lang>/LC_MESSAGES/cubic-clean.mo                  #
#                                                                      #
########################################################################

########################################################################
# Imports
########################################################################

import gettext
import locale
import os

########################################################################
# Global Variables & Constants
########################################################################

DOMAIN = 'cubic-clean'
LOCALE_DIR = '/usr/share/locale'

# Make the system locale active so gettext picks up the user's
# language settings (LANGUAGE, LC_ALL, LANG). Ignore failures: the
# upstream application may already have set the locale, or the
# environment may not define one.
try:
    locale.setlocale(locale.LC_ALL, '')
except locale.Error:
    pass

try:
    _translations = gettext.translation(DOMAIN, localedir=LOCALE_DIR, fallback=True)
    _ = _translations.gettext
except OSError:
    def _(message):
        return message

########################################################################
# Helper Functions
########################################################################


def get_translator():
    """
    Return the active gettext translation object for the cubic-clean
    domain. Useful for tests and tooling.
    """

    return _translations