#!/usr/bin/python3

########################################################################
#                                                                      #
# clean_page.py                                                        #
#                                                                      #
# Wizard page to clean the customized file system using the            #
# cubic-clean utility. The recommended cleanup blocks (1, 2, 4-7)     #
# are selected by default. The documentation block (3) is not          #
# selected by default.                                                 #
#                                                                      #
# Part of the cubic-clean integration.                                 #
#                                                                      #
########################################################################

########################################################################
# Imports
########################################################################

import os
import re
import time

from cubic.constants import LOCK_FILE_NAME, SLEEP_1000_MS
from cubic.utilities import console
from cubic.utilities import displayer
from cubic.utilities import file_utilities
from cubic.utilities import i18n
from cubic.utilities import iso_utilities
from cubic.utilities import logger
from cubic.utilities import model
from cubic.utilities.processor import execute_synchronous

########################################################################
# Global Variables & Constants
########################################################################

name = 'clean_page'

# Translator for the cubic-clean gettext domain. Untranslated strings
# are shown in English as written in the code.
_ = i18n._

# Cleanup blocks offered on this page.
BLOCKS = {
    1: 'APT cache and orphan packages (recommended)',
    2: 'Old logs and temporary files (recommended)',
    3: 'Documentation and man pages (help is lost on the installed system)',
    4: 'Unused locales (keeps Spanish and English)',
    5: 'Python caches (__pycache__, *.pyc)',
    6: 'pip and npm caches',
    7: 'Error reporting tools (apport, whoopsie)',
    8: 'Orphaned kernels (only kernels without a boot image are purged)',
    9: 'Snap: old revisions and cache (aggressive)',
}

# Blocks selected by default. The documentation block (3) is excluded
# because removing it is irreversible on the installed system.
DEFAULT_SELECTED_BLOCKS = [1, 2, 4, 5, 6, 7]

########################################################################
# Helper Functions
########################################################################


def get_selected_blocks():
    """
    Return the list of numbers of the selected cleanup blocks.
    """

    selected_blocks = []
    for block_number in sorted(BLOCKS):
        check_button = model.builder.get_object(f'clean_page__bloque_{block_number}_check_button')
        if check_button is not None and check_button.get_active():
            selected_blocks.append(block_number)

    return selected_blocks


def apply_translations():
    """
    Set the translated labels of this page's widgets.

    The .ui file contains the English source strings; GtkBuilder
    translates widgets with the upstream Cubic domain, so the labels of
    this page are applied here with the dedicated cubic-clean domain.
    """

    widgets = {
        'clean_page__heading_label': 'Clean up the customized Linux file system',
        'clean_page__intro_label': 'Select the cleanup blocks to run. The recommended blocks are selected by default. Click Next to clean the customized file system and continue.',
        'clean_page__note_label': 'Note: blocks 8 and 9 are more aggressive. Firmware and theme cleanup remain available from the terminal: cubic-clean',
    }

    for object_name, text in widgets.items():
        widget = model.builder.get_object(object_name)
        if widget is not None:
            widget.set_label(_(text))

    for block_number, block_text in BLOCKS.items():
        check_button = model.builder.get_object(f'clean_page__bloque_{block_number}_check_button')
        if check_button is not None:
            check_button.set_label(_(block_text))


def update_selection(*args):
    """
    Enable or disable the Next button depending on the selection.
    """

    is_next_sensitive = len(get_selected_blocks()) > 0
    displayer.set_sensitive('next_button', is_next_sensitive)


def run_cleanup(blocks):
    """
    Run cubic-clean synchronously inside the customized file system,
    using pkexec and the clean-root helper command.

    Args:
    blocks : list(int)
        The numbers of the cleanup blocks to run.

    Returns:
    output : str
        The output of the cleanup script.
    is_error : bool
        True if the cleanup failed.
    """

    blocks_text = ','.join(str(block) for block in blocks)
    program = os.path.join(model.application.directory, 'commands', 'clean-root')
    command = ['pkexec', program, model.project.custom_root_directory, f'--bloques={blocks_text}']

    displayer.update_label('clean_page__status_label', _('Cleaning the customized file system...'))
    displayer.set_sensitive('back_button', False)
    displayer.set_sensitive('next_button', False)

    result, exit_status, signal_status = execute_synchronous(command)

    output = result if result else ''
    is_error = exit_status not in (0, None) and signal_status is None and exit_status is not None

    return output, is_error


########################################################################
# Navigation Functions
########################################################################


def setup(action, old_page=None):
    """
    Prepare this page for display.
    """

    if action in ('next', 'back'):

        # Apply the translated labels before checking the blocks.
        apply_translations()

        # Check the default blocks and clear the rest.
        for block_number in sorted(BLOCKS):
            is_default = block_number in DEFAULT_SELECTED_BLOCKS
            displayer.activate_check_button(f'clean_page__bloque_{block_number}_check_button', is_default)

        # Reset the status label.
        displayer.update_label('clean_page__status_label', _('Select the cleanup blocks to run, then click Next.'))

        return

    else:

        logger.log_value('Error', f'Unknown action for clean_page setup: {action}')

        return 'unknown'


def enter(action, old_page=None):
    """
    Perform functions on this page after it is shown.
    """

    if action in ('next', 'back'):

        displayer.reset_buttons(
            back_button_label='❬ Back',
            back_action='back',
            back_button_style=None,
            is_back_sensitive=True,
            is_back_visible=True,
            next_button_label='Next ❭',
            next_action='next',
            next_button_style='suggested-action',
            is_next_sensitive=True,
            is_next_visible=True)

        update_selection()

        return

    else:

        logger.log_value('Error', f'Unknown action for clean_page enter: {action}')

        return 'unknown'


def leave(action, new_page=None):
    """
    Perform functions on this page before leaving it.
    """

    if action == 'back':

        displayer.reset_buttons(is_back_sensitive=False, is_next_sensitive=False)

        return

    elif action == 'next':

        displayer.reset_buttons(is_back_sensitive=False, is_next_sensitive=False)

        selected_blocks = get_selected_blocks()
        if len(selected_blocks) == 0:
            # Nothing to do; continue without cleaning.
            return

        output, is_error = run_cleanup(selected_blocks)

        if is_error:
            displayer.update_label('clean_page__status_label', _('An error occurred while cleaning the customized file system.'), True)
            displayer.set_sensitive('back_button', True)
            return 'error'

        # Report the result.
        match = re.search(r'aprox\. (\d+) MB', output)
        if match:
            message = _('Cleanup complete. Approximately {} MB freed.').format(match.group(1))
        else:
            message = _('Cleanup complete.')
        displayer.update_label('clean_page__status_label', message, False)

        displayer.set_sensitive('back_button', True)
        displayer.set_sensitive('next_button', True)

        # Pause to allow the user to see the result.
        time.sleep(SLEEP_1000_MS)

        return

    elif action == 'quit':

        displayer.reset_buttons(is_back_sensitive=False, is_next_sensitive=False)

        # The terminal continues running whenever the application
        # navigates away from the Terminal page, so the pseudo terminal
        # process must be explicitly killed.
        console.exit_virtual_environment()

        # Delete the virtual environment lock file.
        lock_file_path = os.path.join(model.project.directory, LOCK_FILE_NAME)
        result, exit_status, signal_status = file_utilities.delete_path_as_root(lock_file_path)

        iso_utilities.unmount_iso_and_delete_mount_point(model.project.iso_mount_point)

        return

    else:

        logger.log_value('Error', f'Unknown action for clean_page leave: {action}')

        return 'unknown'


########################################################################
# Signal Handlers
########################################################################


def on_toggled__clean_page__bloque_1_check_button(*args):
    update_selection()


def on_toggled__clean_page__bloque_2_check_button(*args):
    update_selection()


def on_toggled__clean_page__bloque_3_check_button(*args):
    update_selection()


def on_toggled__clean_page__bloque_4_check_button(*args):
    update_selection()


def on_toggled__clean_page__bloque_5_check_button(*args):
    update_selection()


def on_toggled__clean_page__bloque_6_check_button(*args):
    update_selection()


def on_toggled__clean_page__bloque_7_check_button(*args):
    update_selection()


def on_toggled__clean_page__bloque_8_check_button(*args):
    update_selection()


def on_toggled__clean_page__bloque_9_check_button(*args):
    update_selection()