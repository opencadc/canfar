# Server API

Use `canfar.server` to find the Science Platform Servers of your Identity Provider, and to select the one that
new clients use.

[Select a Server](../cli/authentication-contexts.md#select-a-server) explains when you need that. The errors are
on the page [Exceptions](exceptions.md#errors-when-you-log-in-or-select-a-server).

::: canfar.server
    options:
      filters: ["!^_", "!Error$"]
      show_root_heading: false
      show_root_members_full_path: true
