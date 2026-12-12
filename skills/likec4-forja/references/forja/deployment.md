# LikeC4 1.61.1 — deployment model and deployment views: the small print

Exact rules from the 1.61.1 docs for `deployment { }` and `deployment view` that `likec4-dsl` misses or overstates: node kinds and properties, instance naming, deployment relationships, `extend`, view limitations, filtering, navigation, groups (shared-parent rule) and `includeAncestors`.

## Deployment node kinds (specification)

- Every node kind must be declared with `deploymentNode <kind>` in `specification` (same approach as element kinds).
- A kind can carry the same `style` options as elements (e.g. `color`, `icon`, `multiple true`) and common properties for all nodes of that kind (`notation`, `technology`):

```likec4
specification {
  deploymentNode environment
  deploymentNode kubernetes {
    style {
      color blue
      icon tech:kubernetes
      multiple true
    }
  }
  deploymentNode vm {
    notation 'Virtual Machine'
    technology 'VMware'
  }
}
```

Source: https://likec4.dev/dsl/deployment/model/ (LikeC4 1.61.1)

## Deployment nodes: naming, nesting, properties, rendering

- Hierarchical; two equivalent forms: `zone zone1 { ... }` (kind first) or `zone2 = zone { ... }` (name first, with `=`).
- Node names must be unique within their container (parent node) — same rules as element names in the logical model.
- Nodes accept the same properties as logical elements: tags, `title`, `technology`, `summary`, `description` (Markdown with `'''`), `link`, `metadata`, `style`. Title can be inline (`environment prod 'Production' { ... }`) or as `title '...'` inside the body.
- Rendering: **leaf** nodes show their `summary` (or `description` when no summary) directly in the view; **container** nodes stay title-only, their description only in the details popup.
- Details popup of nodes/instances shows properties, links, metadata, views and position in the deployment hierarchy; instance details show the instance overrides and give access to the logical element's details. In React integrations, popups need `enableElementDetails`.

Source: https://likec4.dev/dsl/deployment/model/ (LikeC4 1.61.1)

## Extending deployment nodes

`extend` works on deployment nodes as in the logical model; the extended node must be referenced by its **fully qualified name**, and you can add children and additional properties:

```likec4
// deployments/prod.c4
deployment { environment prod }
// deployments/prod/zone-eu.c4
deployment {
  extend prod {
    zone eu
  }
}
```

Source: https://likec4.dev/dsl/deployment/model/ (LikeC4 1.61.1)

## Deployed instances (`instanceOf`)

- `instanceOf <logical FQN>` deploys a logical element into a node. **Default instance name = the element's own (last) name**: `instanceOf frontend.ui` inside `prod.eu.zone1` becomes `prod.eu.zone1.ui`. So anonymous instances are still addressable by that name.
- Name explicitly with `name = instanceOf fqn`; needed for two instances of the same element in the same node (otherwise the default names collide):

```likec4
zone zone2 {
  ui = instanceOf frontend.ui
  api1 = instanceOf backend.api
  api2 = instanceOf backend.api
}
```

- Instances can be placed at **any level**, not only in leaf nodes (e.g. `db = instanceOf database` directly in `zone eu`, shared between zones).
- An instance **inherits properties and styling** from the logical element; override them in a body (title, technology, icon, `style`, tags, metadata...). A title can also be given inline: `db = instanceOf database 'Primary DB'`.

```likec4
db = instanceOf database {
  title 'Primary DB'
  technology 'PostgreSQL with streaming replication'
  icon tech:postgresql
  style { color red }
}
```

Source: https://likec4.dev/dsl/deployment/model/ (LikeC4 1.61.1)

## Deployment relationships

- The deployment model **inherits** all relationships of the logical model; you only write the extra ones that exist only physically (e.g. replication between two instances of the same logical element).
- Endpoints can be instances, deployment nodes (the docs' filtering example has `eu -> prod.db "rel3"` from a zone node) and **nested logical children of a deployed instance**: `vm2.db -> vm1.db.repl_log 'replicates'` (`repl_log` is a child of the logical `database`).
- They can be kinded (`-[streaming]->`, kind declared with `relationship streaming` in `specification`) and take the same properties as logical relationships (tags, `title`, `description`, ...).
- Bidirectional: `<->` or `-[kind]<->`; rendered with arrows at both ends by default and can be included/excluded from either endpoint in predicates.

```likec4
deployment {
  environment prod {
    vm vm1 { db = instanceOf database 'Primary DB' }
    vm vm2 { db = instanceOf database 'Standby DB' }
    vm2.db -[streaming]-> vm1.db {
      #next #live
      title 'replicates'
      description 'Streaming replication'
    }
  }
}
```

Source: https://likec4.dev/dsl/deployment/model/ (LikeC4 1.61.1)

## Deployment view: definition and predicates

- `deployment view <id> { ... }` inside `views`; accepts `title`, `link` etc. Predicates are the same as in element views (`include`, `exclude`, `*`, `.*`, `.**`, `->`, `where`), but they refer to **deployment nodes and instances** (deployment FQNs such as `prod.eu.zone1.ui`), not logical elements. Typical: `include prod.**`.

Source: https://likec4.dev/dsl/deployment/views/ (LikeC4 1.61.1)

## Deployment view limitations (what is ignored / unsupported)

- Element `with { ... }` supports **only `navigateTo`**. Any other property is **ignored**, and an element `with` **without** `navigateTo` **includes nothing**. Use `style` rules for appearance.
- Relationship `with { ... }` **does** work (`include * -> * with { color red }`).
- **Not supported**: shared styles from the `views` block, global styles (`global style ...`) and global predicate groups.
- The relationships browser and relationship details popup work on the **logical** model: the browser is available for instances and shows the logical element's relationships; relationships defined in the deployment model are **not** shown in the relationship details popup.

```likec4
deployment view prod {
  include *                                   // works
  include * where tag is #next                // works
  include server with { navigateTo server_deployment }  // works
  include server with { color red }           // ignored, only navigateTo is supported
  style server { color red }                  // works
  include * -> * with { color red }           // works
  global style applications                   // not supported
}
```

Source: https://likec4.dev/dsl/deployment/views/ (LikeC4 1.61.1)

## Navigation from deployment nodes/instances

`include <node or instance> with { navigateTo <viewId> }`; the target must be an existing view (any view; the docs' example targets another deployment view: `deployment view server_deployment { include server.* }`).

Source: https://likec4.dev/dsl/deployment/views/ (LikeC4 1.61.1)

## Filtering (`where`) in deployment views

What a condition sees on each kind of element:

| Element | tags | kind | metadata |
|---|---|---|---|
| Deployed instance | logical tags **+** instance tags | the logical element's kind | instance metadata **replaces** the logical element's |
| Child of an instance | the child's logical tags | the child's kind | (not stated) |
| Deployment node | deployment-model tags | the node's kind | deployment-model metadata |

- **Tags are not inherited from parent nodes/elements** (a node tagged `#beta` does not tag the instances inside it).
- `source.metadata.*` / `target.metadata.*` on relationship endpoints follow the same instance metadata rules; works in `include` and `exclude`.
- Endpoint selection matters: in the docs' example `include prod.eu -> prod.db where source.tag is #sigma` includes **nothing** (the source is the node `eu`, tagged `#beta`), while `include prod.eu.* -> prod.db where source.tag is #sigma` includes the backend instance's relation.

```likec4
deployment view prod {
  include * -> *
  exclude * -> * where target.metadata.zone is "restricted"
}
```

Source: https://likec4.dev/dsl/deployment/views/ (LikeC4 1.61.1)

## Groups in deployment views (shared-parent rule)

- `group ['title'] { ... }` draws a boundary around nodes/instances **without changing the deployment model**; accepts `color`, `border`, `opacity`; can be unnamed or nested; contains deployment `include`/`exclude` predicates; same ordering rules as element-view groups.
- Unlike element groups, a deployment group is placed **inside the shared visible deployment parent** of its members (including ancestors added by `includeAncestors true`).
- **All members must share the same deployment parent.** Selecting nodes under different parents is an **error**, even if those parents are not visible or share a common ancestor. Fix: one group per deployment container. This also applies to relationship endpoints and to selections inside nested groups.
- If a parent and its descendants are selected in the same group, the group wraps the parent (hierarchy preserved); the parent is the member checked for the rule.
- **Not supported inside deployment groups**: shared predicate groups and styles.

```likec4
deployment view production {
  include prod
  group 'Layer 2' { include prod.app1, prod.app2 }   // both inside prod
  group 'Layer 3' { include prod.api }
}
```

Source: https://likec4.dev/dsl/deployment/views/ (LikeC4 1.61.1)

## `includeAncestors`

View-level attribute `includeAncestors true`: forces **all ancestors of already visible elements** to be shown, to see where each element is deployed. It does **not** change which relationships are visible; it is a representation preference only.

```likec4
deployment view ancestors_test {
  includeAncestors true
  include hyp1.vm.tomcat1.svc1
  include hyp2.vm.tomcat2.svc2
}
```

The deployment pages of 1.61.1 document no deployment-specific `rank` rules.

Source: https://likec4.dev/dsl/deployment/views/ (LikeC4 1.61.1)

## Corrections to likec4-dsl

- "Additional relationships can be defined between deployment nodes or **named** instances": anonymous instances are named too — "by default, instance has same name, i.e. it becomes 'prod.eu.zone1.ui'" — and endpoints can also be nested children of an instance (`vm2.db -> vm1.db.repl_log`).
- "Overrides are view-local, support selectors and `where` filters, and the last matching navigation override wins": the 1.61.1 deployment docs do not state any of this; they only say element `with` supports `navigateTo` and "the target must be an existing view".
- "Instance metadata replaces logical metadata **as a whole** when present, otherwise logical metadata is the fallback" and "nested children use the logical child ... metadata": the docs only say "metadata defined in deployment model replaces metadata from the model element"; the fallback and the children's metadata are not documented.
- The multi-environment example writes `deploymentNode environment { notation "Environment"; style { color gray } }`: the docs never show `;` separators; write properties on separate lines as in the docs.
- Missing in likec4-dsl and easy to get wrong: an element `with` without `navigateTo` "includes nothing" (not just "ignored"); relationship `with` does work; global predicate groups and `views`-block shared styles are also unsupported; deployment groups must have members with the same deployment parent (error otherwise).

Source: https://likec4.dev/dsl/deployment/model/ and https://likec4.dev/dsl/deployment/views/ (LikeC4 1.61.1)
