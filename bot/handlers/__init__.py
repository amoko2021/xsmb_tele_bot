from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from .handle_command import handle_start, handle_xsmb, handle_invite
from .handle_command_admin import (
    handle_admin_manager,
)
from .handle_callback import (
    check_channel,
    check_join_bonus,
    change_wallet,
    receive_wallet,
    change_page,
    pick_number,
    confirm_guess,
    withdraw_money,
    pick_withdraw_amount,
    confirm_withdraw,
    admin_withdraw_confirm,
    admin_withdraw_decline,
    admin_withdraw_decline_privacy,
    receive_decline_reason,
    settings_callback,
    language_callback,
    switch_language_callback,
)
from .handle_text import (
    handle_text_xsmb_hom_nay,
    handle_text_account,
    handle_text_guess_number,
    handle_text_settings,
)
from .handle_callback_admin import (
    callback_send_message_to_user,
    callback_admin_stats,
    receive_user_id_for_message,
    send_message_to_user,
    callback_admin_send_broadcast,
    receive_broadcast_message,
    callback_admin_send_channel_join_message,
    callback_admin_check_user_info,
    receive_user_id_to_check_info,
    callback_admin_add_balance_to_user,
    receive_id_to_add_balance,
    receive_amount_to_add,
    callback_admin_send_paid_content_to_user,
    receive_user_id_for_paid_content,
    receive_file_id_for_paid_content,
    receive_caption_for_paid_content,
    receive_amount_for_paid_content,
    callback_admin_send_paid_content_to_all,
    receive_file_id_for_paid_content_all,
    receive_caption_for_paid_content_all,
    receive_amount_for_paid_content_all,
)
from bot.states.wallet_state import ChangeWalletState
from bot.states.send_message_state import SendMessageState
from bot.states.send_message_to_user_state import SendMessageToUserState
from bot.states.send_user_id_to_check_info import SendIdToCheckInfo
from bot.states.send_amount_to_add import SendAmountToAdd
from bot.states.send_paid_content_to_user import SendPaidContentToUserState
from bot.states.send_paid_content_to_all_state import SendPaidContentToAllState
from bot.states.decline_withdraw_state import DeclineWithdrawState
from aiogram.enums import ChatType


def register_handlers(router: Router):
    # Handle command
    router.message.register(
        handle_start, CommandStart(), F.chat.type == ChatType.PRIVATE
    )
    router.message.register(handle_xsmb, Command("xsmb"))
    router.message.register(
        handle_text_guess_number, Command("dudoan"), F.chat.type == ChatType.PRIVATE
    )
    router.message.register(
        handle_invite, Command("invite"), F.chat.type == ChatType.PRIVATE
    )
    router.message.register(
        handle_admin_manager, Command("admin"), F.chat.type == ChatType.PRIVATE
    )

    # Handle text
    router.message.register(
        handle_text_xsmb_hom_nay,
        F.text == "🎯 Xổ số hôm nay",
        F.chat.type == ChatType.PRIVATE,
    )
    router.message.register(
        handle_text_account, F.text == "Tài khoản", F.chat.type == ChatType.PRIVATE
    )
    router.message.register(
        handle_text_guess_number,
        F.text == "🎁Dự đoán XSMB",
        F.chat.type == ChatType.PRIVATE,
    )
    router.message.register(
        handle_invite,
        F.text == "Mời bạn bè nhận thưởng",
        F.chat.type == ChatType.PRIVATE,
    )
    router.message.register(
        handle_text_settings,
        F.text == "⚙️ Cài đặt",
        F.chat.type == ChatType.PRIVATE,
    )

    # Handle callback
    router.callback_query.register(check_channel, F.data.startswith("check_channel:"))
    router.callback_query.register(check_join_bonus, F.data == "check_join_bonus")
    router.callback_query.register(change_wallet, F.data == "change_wallet")
    router.callback_query.register(change_page, F.data.startswith("guess_page_"))
    router.callback_query.register(pick_number, F.data.startswith("guess_pick_"))
    router.callback_query.register(confirm_guess, F.data == "guess_confirm")
    router.callback_query.register(withdraw_money, F.data == "withdraw")
    router.callback_query.register(
        pick_withdraw_amount, F.data.startswith("withdraw_pick_")
    )
    router.callback_query.register(confirm_withdraw, F.data == "withdraw_confirm")
    router.callback_query.register(
        admin_withdraw_confirm, F.data.startswith("admin_withdraw_confirm_to_")
    )
    router.callback_query.register(
        admin_withdraw_decline, F.data.startswith("admin_withdraw_decline_")
    )
    router.callback_query.register(
        admin_withdraw_decline_privacy, F.data.startswith("admin_withdraw_decline_privacy_")
    )
    router.callback_query.register(
        callback_send_message_to_user, F.data == "admin_send_message_to_user"
    )
    router.callback_query.register(
        callback_admin_stats, F.data == "admin_user_statistics"
    )
    router.callback_query.register(
        callback_admin_send_broadcast, F.data == "admin_broadcast_message"
    )
    router.callback_query.register(
        callback_admin_send_channel_join_message, F.data == "admin_send_channel_join_message"
    )
    router.callback_query.register(
        callback_admin_check_user_info, F.data == "admin_check_user_info"
    )
    router.callback_query.register(
        callback_admin_add_balance_to_user, F.data == "admin_add_balance_to_user"
    )
    router.callback_query.register(
        callback_admin_send_paid_content_to_user,
        F.data == "admin_send_paid_content_to_user",
    )
    router.callback_query.register(
        callback_admin_send_paid_content_to_all,
        F.data == "admin_send_paid_content_to_all",
    )
    router.callback_query.register(settings_callback, F.data == "settings")
    router.callback_query.register(language_callback, F.data == "settings_language")
    router.callback_query.register(switch_language_callback, F.data.startswith("lang_"))

    # Handle input
    router.message.register(receive_wallet, ChangeWalletState.waiting_for_wallet)
    router.message.register(receive_broadcast_message, SendMessageState.message)
    router.message.register(receive_user_id_for_message, SendMessageToUserState.user_id)
    router.message.register(send_message_to_user, SendMessageToUserState.message)
    router.message.register(receive_user_id_to_check_info, SendIdToCheckInfo.user_id)
    router.message.register(receive_id_to_add_balance, SendAmountToAdd.user_id)
    router.message.register(receive_amount_to_add, SendAmountToAdd.amount)
    router.message.register(receive_user_id_for_paid_content, SendPaidContentToUserState.user_id)
    router.message.register(receive_file_id_for_paid_content, SendPaidContentToUserState.file_id)
    router.message.register(receive_caption_for_paid_content, SendPaidContentToUserState.caption)
    router.message.register(receive_amount_for_paid_content, SendPaidContentToUserState.amount)
    router.message.register(receive_file_id_for_paid_content_all, SendPaidContentToAllState.file_id)
    router.message.register(receive_caption_for_paid_content_all, SendPaidContentToAllState.caption)
    router.message.register(receive_amount_for_paid_content_all, SendPaidContentToAllState.amount)
    router.message.register(receive_decline_reason, DeclineWithdrawState.waiting_for_reason)
