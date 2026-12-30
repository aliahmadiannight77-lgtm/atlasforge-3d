# AtlasForge Studio design reference review

AtlasForge remains a static HTML/CSS/JavaScript website on Cloudflare. The interface below is implemented natively, not an installed React component suite: no third-party premium component code or registry credentials included. Free/public component examples inform the interaction design. Original AtlasForge logo, icon and hero artwork are vector graphics, not actual asset renders.

| Source | Selected reference | AtlasForge adaptation |
|---|---|---|
| [Nexus UI](https://www.nexus-ui.com/components) | [Copy Button](https://www.nexus-ui.com/components/copy-button), [Animated Tabs](https://www.nexus-ui.com/components/animated-tabs), [Bento Grid](https://www.nexus-ui.com/components/bento-grid), marked free | Copy acknowledgement, animated manager tabs, grouped collection panels |
| [Bundui](https://bundui.io/) | [Command](https://bundui.io/components/command), [Sidebar](https://bundui.io/components/sidebar) public examples | Keyboard search palette and navigation hierarchy |
| [Gauge UI](https://www.gauge-ui.dev/) | [MIT-licensed SVG gauge primitives](https://github.com/doddiskula/gauge-ui) | Native SVG release coverage gauge, computed from the actual catalog |
| [uibrik](https://uibrik.com/components) | [Dot Grid](https://uibrik.com/components/dot-grid), public background example | Subtle CSS coordinate texture behind brand illustration |
| [Efferd](https://efferd.com/blocks/app-shell) | Free App Shell 5 and [Header 1](https://efferd.com/blocks/header) | Inset developer workspace, sticky header, compact mobile drawer |
| [Kibo UI](https://www.kibo-ui.com/) | Free/open source [Code Block](https://www.kibo-ui.com/components/code-block), [Theme Switcher](https://www.kibo-ui.com/components/theme-switcher) | Line numbers, syntax highlight, light/dark/system appearance |

Paid Pro samples were not copied or installed. Third-party React implementations were not imported, both to retain the existing buildless architecture and to avoid redistributing code with unverified license terms. Existing vendored model-viewer license stays unchanged.

Actual catalog values drive all counters, coverage and search. No model geometry has been added.
