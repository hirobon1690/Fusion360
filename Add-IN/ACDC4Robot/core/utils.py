# -*- coding: utf-8 -*-
"""
contains common useful functions for this project
"""
import adsk, adsk.core, adsk.fusion
import re

def get_all_joints_safe(root_comp: adsk.fusion.Component):
    """
    Return all joints under a root component.

    Some existing Fusion designs can make Component.allJoints raise
    InternalValidationError before the caller can inspect individual joints.
    In that case, collect joints from each occurrence instead.
    """
    try:
        return list(root_comp.allJoints)
    except RuntimeError as err:
        text_palette = None
        try:
            text_palette = adsk.core.Application.get().userInterface.palettes.itemById("TextCommands")
            if not text_palette.isVisible:
                text_palette.isVisible = True
            text_palette.writeText(
                "ACDC4Robot: root.allJoints failed; using occurrence joints fallback. {}".format(err)
            )
        except:
            pass

    joints = []
    seen = set()

    def add_joint(joint):
        key = None
        for attr in ("entityToken", "tempId"):
            try:
                key = getattr(joint, attr)
                if key:
                    break
            except:
                pass
        if not key:
            try:
                key = "{}|{}|{}".format(
                    joint.name,
                    joint.occurrenceOne.fullPathName,
                    joint.occurrenceTwo.fullPathName,
                )
            except:
                key = id(joint)

        if key in seen:
            return
        seen.add(key)
        joints.append(joint)

    try:
        for joint in root_comp.joints:
            add_joint(joint)
    except:
        pass

    try:
        occs = root_comp.allOccurrences
        for occ in occs:
            try:
                for joint in occ.joints:
                    add_joint(joint)
            except Exception as err:
                if text_palette:
                    try:
                        text_palette.writeText(
                            "ACDC4Robot: skipped joints for {}. {}".format(occ.fullPathName, err)
                        )
                    except:
                        pass
    except Exception as err:
        if text_palette:
            try:
                text_palette.writeText("ACDC4Robot: occurrence joints fallback failed. {}".format(err))
            except:
                pass

    return joints

## https://github.com/django/django/blob/master/django/utils/text.py
def get_valid_filename(s):
    """
    Return the given string converted to a string that can be used for a clean
    filename. Remove leading and trailing spaces; convert other spaces to
    underscores; and remove anything that is not an alphanumeric, dash,
    underscore, or dot.
    >>> get_valid_filename("john's portrait in 2004.jpg")
    'johns_portrait_in_2004.jpg'
    """
    # Replace the number `:#+` by `-`
    s = re.sub(r':.*?\+', '_', s)
    # Remove the number at the end of the full path name
    s = re.sub(r':.*$', '', s)

    s = str(s).strip().replace(' ', '-')
    return re.sub(r'(?u)[^-\w.]', '', s)

def error_box(message: str):
    """
    a message box to show error message

    Args:
    message: str
        the message to show
    """
    app = adsk.core.Application.get()
    ui = app.userInterface
    box_title = "ACDC4Robot Error"
    buttons = adsk.core.MessageBoxButtonTypes.OKButtonType
    icon = adsk.core.MessageBoxIconTypes.WarningIconType

    _ = ui.messageBox(message, box_title, buttons, icon)

def terminate_box():
    """
    terminate currently running command
    """
    app = adsk.core.Application.get()
    ui = app.userInterface

    _ = ui.terminateActiveCommand()
