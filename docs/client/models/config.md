# Configuration Models

These models describe every key of your configuration file, and `ConfigurationEditor` changes and saves it.
[Change a setting](../configuration.md#edit) shows how, and [Keys](../configuration.md#keys) explains each key.

::: canfar.models.config
    options:
      filters: ["!^_", "!^settings_customise_sources$"]
      inherited_members: false
      merge_init_into_class: false
      show_root_heading: false
      show_root_members_full_path: true

::: canfar.config.editor.ConfigurationEditor
    options:
      merge_init_into_class: false
