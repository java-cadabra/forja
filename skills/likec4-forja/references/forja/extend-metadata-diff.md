# extend, metadata merging and diffs: the small print (LikeC4 1.61.1)

What `extend` of elements and relationships can add and how it is matched, how metadata values merge (and when they override instead), what `extend` cannot do, the rules of `diff` blocks, and what `getMetadata` returns.

Read it next to `likec4-dsl` (references/model.md, references/diffs.md); it only adds what those miss or state imprecisely.

## Extend an element

- All `.c4` files are merged into one model; `extend` enriches an element defined in another file.
- The target must be written as a **fully qualified name**, even if it is nested:

```likec4
model {
  extend service2       // ⛔️ Error: service2 not found in the global scope
  extend cloud.service2 // ✅ Resolved by fully qualified name
}
```

- The body **inherits the scope of the target** (its parent scope): siblings are reachable by short name.

```likec4
model {
  extend cloud {
    service2 = service 'Some Service 2'
    service2 -> service1 // ✅ service1 is known inside 'cloud'
  }
}
```

- What the docs list as extendable: nested elements, relationships, tags (`#a #b`), `link` (URL or relative path, with optional label) and `metadata`. Nothing else (title, description, technology, style) is documented for `extend`.
- The same element can be extended many times, in different files; everything is merged.

Source: https://likec4.dev/dsl/extend/ (LikeC4 1.61.1)

## Extend a relationship: how it is matched

A relationship is uniquely identified by **all** of these, and the `extend` must reproduce them:

- source element
- target element
- direction (`->` or `<->`)
- relationship kind (if specified)
- title (if specified)

```likec4
model {
  frontend -> api "Makes requests"          // untyped
  frontend -[sync]-> api "Makes requests"   // typed, same title: a DIFFERENT relation

  extend frontend -> api "Makes requests" {          // matches only the untyped one
    #critical
    link https://grafana.example.com/d/api-latency 'Latency dashboard'
    metadata { latency_p95 '150ms' }
  }
  extend frontend -[sync]-> api "Makes requests" {   // matches only the sync one
    metadata { latency_p95 '80ms' }
  }
}
```

- Omitting the kind does not "pick one of" the typed relations: it identifies the **untyped** relation with that source, target, direction and title.
- `<->` and `->` between the same elements are different relations; write the same arrow as the definition.
- **Title normalization**: no title and an empty title `""` are the same (both normalized to `""`). `extend a -> b` matches both `a -> b` and `a -> b ""`, and nothing with a non-empty title.
- What can be added: tags, links and metadata.
- **Deployment model**: extending relationships is supported **only for the logical model**; deployment relationships "cannot be extended at this time".
- Inside a `diff`, relationships cannot be extended at all (see below).

Source: https://likec4.dev/dsl/extend/ (LikeC4 1.61.1)

## Metadata values and duplicate keys (no extend)

- Values: strings, booleans (`true`/`false`) or arrays of strings (`tags ['a', 'b']`); single and array values can be mixed in one block. Complex data: JSON or YAML inside a string.
- The same key repeated **inside one block** collects all values into one array, **in definition order**; arrays are flattened:

```likec4
metadata {
  owner ['team-a', 'team-b']
  owner 'team-c'           // Result: owner: ['team-a', 'team-b', 'team-c']
  ports ['8080', '9090']
  ports ['3000', '4000']   // Result: ports: ['8080', '9090', '3000', '4000']
}
```

- Properties are shown sorted alphabetically, whatever the order in the DSL.

Source: https://likec4.dev/dsl/model/ (LikeC4 1.61.1)

## Metadata merging with extend (model block)

Applies to `extend` of elements **and** of relationships inside `model`:

- New keys are added.
- Duplicate keys: values of both sides are merged into an array (string + string, string + array, array + array), originals first, then each extend.
- Duplicate values are de-duplicated.
- If only **one unique value** remains, it is stored as a **string**, not an array.

```likec4
model {
  component api {
    metadata {
      environment 'production'
      tags ['backend', 'api']
    }
  }
}
model {
  extend api {
    metadata {
      environment 'production'   // duplicate value
      tags ['api', 'critical']   // 'api' is duplicate
    }
  }
}
// Result: { environment: 'production', tags: ['backend', 'api', 'critical'] }
```

Several extends across files accumulate: `protocol 'TCP'` + extend `'SSL'` + extend `'TLS'` on the same relation gives `protocol: ['TCP', 'SSL', 'TLS']`.

Source: https://likec4.dev/dsl/extend/ (LikeC4 1.61.1)

## extend inside a diff: override, not merge

- In a `diff`'s `add` block, `extend` of an existing element **overrides** metadata keys instead of merging them into arrays.
- On **apply**, the extend is written into the element definition: tags and links are added if missing, metadata keys override existing ones, child elements and relationships go to the **end** of the element body. The **To-be** mode of the compare view shows the same result.
- Two diffs that set the same metadata key of an element to different values **overlap** (warning on both).

Source: https://likec4.dev/dsl/diff/ (LikeC4 1.61.1)

## Diff rules the official skill leaves out

- Removing a relationship matches it by source, target, kind, title and direction (same identity as `extend`).
- Removing an element removes its descendants and all their relationships.
- **Validation errors**: a removed element/relationship that does not exist (for example, the model changed after the diff was written); an added element that already exists; removing elements added by a diff; extending relationships (remove it and add a new one instead); a dynamic view id already in use. A diff with errors cannot be applied.
- **Overlaps** (warnings, never resolved automatically): both remove or both add the same element/relationship; same metadata key set to different values; one removes an element the other extends, relates to or adds children to; one uses an element only the other adds.
- Views can reference elements added by a diff: in the "as is" model those references are ignored. A view scoped (`view of`) to an element added by a diff exists only in the "to-be" state.
- Where apply writes: a relationship goes to the `model` block that defines the root element of its source; new root elements go to the `model` block with the most root elements; dynamic views move into a `views` block. Views scoped to removed elements and dynamic steps with removed elements are removed too.
- Apply deletes the title, the description, the comments of the diff and the comment lines right above it; only comments inside the braces of an added element survive.
- Apply never changes other diffs: if it breaks one, the result names it. Safe delete never changes references in diffs either: the dry run lists them.
- Compare modes: **As-is**, **Changes** (added green, removed red and faded, modified orange), **To-be**; all share one layout. A dynamic view of a diff appears under **In this diff**, its URL carries `?diff=`, its **As-is** is empty, and **Changes** is the default.
- A static build (`likec4 build`) includes the diffs of its sources; to build without a diff, exclude its file in the project config. Views that reference elements added by an excluded diff become invalid.
- Safe delete exits with 1 if errors remain in changed files or new errors appear in other files (for example, in diffs), and also if the element or the diff does not exist. MCP tools: `removal-impact`, `list-diffs`.

Source: https://likec4.dev/dsl/diff/ (LikeC4 1.61.1)

## getMetadata in the Model API

```ts
hasMetadata(): boolean;
getMetadata(): Record<string, string | string[]>;
getMetadata(key: string): string | string[] | undefined;
```

- Values are `string | string[]`: booleans are stored as **strings** (`critical true` → `'true'`), so compare with `=== 'true'`.
- `getMetadata` returns the merged result: after extends a key can be a string (one unique value) or an array (several). Always branch with `Array.isArray`:

```ts
const teams = el.getMetadata('teams')
const isPlatform = Array.isArray(teams) ? teams.includes('platform') : teams === 'platform'
```

- Merging summary given by the API page: string + string = array (if different), string + array = array, array + array = array, duplicates removed, single-value arrays converted back to strings.

Source: https://likec4.dev/tooling/model-api/reference/ (LikeC4 1.61.1)

## Corrections to likec4-dsl

- **"Ambiguous" untyped matcher** (SKILL.md, "Relationship-extension matchers"; references/model.md "silently targets the wrong relation"): the docs make kind part of the identity, so `extend api -> queue "publishes"` is neither ambiguous nor a match for a typed relation; it targets the untyped relation (docs: "Typed relation with same title (different relation!)").
- **Identity is incomplete** ("source + target + kind (+ title when needed)"): the docs also list **direction** (`->` or `<->`), and the title always counts when specified; no title equals `""`.
- **"Duplicate keys become arrays"** (SKILL.md, quick reference): only partly true. Duplicate values are de-duplicated, a single unique value stays a string, and inside a `diff` "an `extend` ... overrides metadata keys instead".
- **Metadata value types** (references/model.md: "value is string or array of strings"): the DSL also accepts booleans (`true`/`false`), which the Model API returns as the strings `'true'`/`'false'`.
- **`safe-delete --scoped-views`** (references/diffs.md): the 1.61.1 diff page documents only `--dry-run`, `--orphans` and `--dynamic-steps`; it says views scoped to a removed element are removed "only on request" but names no flag. Check `likec4 safe-delete --help` before relying on it.

Source: https://likec4.dev/dsl/diff/ (LikeC4 1.61.1)
