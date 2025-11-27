from menu.logic.items import MenuItem
from menu.logic.settings import SettingsManager


def create_menu(menu_structure, action_map, settings):
    """
    Создает иерархию меню на основе конфигурации.

    :param menu_structure: Словарь со структурой меню (из config.py).
    :param action_map: Словарь, сопоставляющий имена действий с функциями.
    :param settings: Экземпляр SettingsManager.
    :return: Список объектов MenuItem для корневого меню.
    """
    menu_items = []
    for item_name, item_config in menu_structure.items():
        if "submenu" in item_config:
            # Рекурсивно создаем подменю
            submenu_items = []
            for sub_item in item_config["submenu"]:
                if "action" in sub_item:
                    action = action_map.get(sub_item["action"])
                    submenu_items.append(MenuItem(sub_item["name"], action=action))
                else:
                    default_value = sub_item.get("default")
                    value = settings.get(sub_item["key"], default_value)
                    submenu_items.append(MenuItem(
                        name=sub_item["name"],
                        editable=True,
                        value=value,
                        min_val=sub_item["min"],
                        max_val=sub_item["max"],
                        value_type=sub_item["type"],
                        settings_key=sub_item["key"]
                    ))
            menu_items.append(MenuItem(item_name, submenu=submenu_items))
        elif "action" in item_config:
            # Назначаем действие из карты действий
            action = action_map.get(item_config["action"])
            menu_items.append(MenuItem(item_name, action=action))
        else:
            # Если нет ни подменю, ни действия
            menu_items.append(MenuItem(item_name))

    return menu_items
