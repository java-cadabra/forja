# Dynamic views: the small print (LikeC4 1.61.1)

Complements `likec4-dsl/references/dynamic-views.md`: only what that file omits or states without support in the 1.61.1 docs. Covers steps (self-calls, derived titles, chains), flow-control frames, notes, navigateTo, variants and their limits, actor order, include/style rules, and corrections.

## What a dynamic view body accepts

- Steps, flow-control blocks, `include` predicates and `style` rules. Docs: "a dynamic view accepts `include` predicates (to add elements that do not participate in steps; `exclude` is not supported) and `style` rules."
- **Never write `exclude` in a dynamic view.** To hide something, do not put it in a step.
- `include` is for context elements (e.g. parent containers) that take no part in steps. In the `sequence` variant it also sets actor order (see below).
- The steps are defined only in the view, "without polluting the model": a step does not need to exist as a model relationship (the docs example has `web -> api 'POST request'` while the model has `web -> api 'requests'`).
- View properties (`title`, `description`, `tags`, `links`, `routing`, `order`) "must be defined before any predicates". The docs show `variant sequence` on the line before `title`.

```likec4
dynamic view example {
  title 'Dynamic View Example'
  customer -> web 'opens in browser'
  api -> auth            // title is derived from the model
  api -> api 'process request' // allow self-call
  web <- api 'returns JSON'    // reverse direction, a response
  include cloud, ui, backend   // elements not participating in steps
  style cloud {
    color muted
    opacity 0%
  }
}
```

- A step without a title takes the title of the model relationship (`api -> auth // title is derived from the model`).
- Self-calls (`api -> api`) are allowed.
- `style` rules work as in element views; the docs example mutes a container that is only included for context (`color muted`, `opacity 0%`).

Source: https://likec4.dev/dsl/views/dynamic/ (LikeC4 1.61.1)

## Continuous steps (chains) and automatic backward detection

A chain detects the backward direction by itself: `A -> B -> A` is the same as `A -> B; A <- B`.

```likec4
dynamic view example {
  customer
     -> web
     -> api // same as web -> api
     -> web // same as web <- api
}
```

Nested steps are processed too: `A -> B -> C -> D -> B -> A` equals `A -> B`, `B -> C`, `C -> D`, `D -> B`, `A <- B` (the last hop is backward). So a return hop inside a `->` chain that goes back to the element it came from is a response step, with no `<-` written. (`D -> B` is not backward: it was never `B -> D`.)

Source: https://likec4.dev/dsl/views/dynamic/ (LikeC4 1.61.1)

## Flow-control frames: the status and the exact rules

- **Experimental** in 1.61.1: "Flow control blocks are experimental — syntax and rendering may still change." Tell the user this when you introduce them.
- They are rendered as **nested frames** (`par`, `opt`, `loop`, …) **in the `sequence` variant**, "mirroring classic sequence-diagram fragments". The docs do not say how the `diagram` variant draws them.
- Keywords: `parallel`/`par`, `opt`, `loop`, `break`, `alt` with branches `when`/`if`/`else`, `try` with optional `catch` and `finally`. Every block takes an optional title.
- `break` "interrupts the enclosing flow (e.g. exits a loop)"; the docs example puts it inside `loop`.
- `alt`: "Branches are allowed only inside `alt`, and `alt` accepts only branches." `if` is an alias of `when`. The docs example mixes `when`, `if` and `else` in one `alt`.
- `try`: "`catch` and `finally` are optional". The only documented layout chains them on the closing brace: `try { … } catch 'on failure' { … } finally { … }`.
- Nesting: "to any depth (except `parallel` directly inside `parallel`)". The ban is on **direct** nesting only: "It can still be nested in other blocks (e.g. `parallel` → `opt` → `parallel`)."

```likec4
parallel {
  api -> cache
  opt 'if not cached' {
    parallel {          // OK: not directly inside parallel
      api -> db
      api -> search
    }
  }
}
```

(Adapted from the documented rule; the docs give the path `parallel` → `opt` → `parallel` in prose.)

Source: https://likec4.dev/dsl/views/dynamic/ (LikeC4 1.61.1)

## Step body: notes and navigateTo

`notes` adds information to a step and supports Markdown. It also works on steps inside flow-control blocks:

```likec4
parallel {
  api -> cache {
    notes '''
      **What it does**:
      - requests session-scoped data
      - updates TTL
    '''
  }
}
```

- `[[cloud.api]]` links to elements and views work only in notes with **triple quotes**: "Notes with triple quotes can link elements and views".
- `navigateTo`: "Steps can navigate to other **dynamic** views". The target in the docs is a `dynamic view`, and it may be empty apart from its title:

```likec4
dynamic view level1 {
  ui -> api {
    navigateTo moreDetails
  }
}
dynamic view moreDetails {
  title 'Some details'
}
```

Source: https://likec4.dev/dsl/views/dynamic/ (LikeC4 1.61.1)

## Variants: diagram vs sequence, and the leaf-only limit

- Two variants: `diagram` (**default**) and `sequence`. Set them with the `variant` property: `variant sequence` (or `variant diagram`).
- **Sequence works only with leaf elements**: "The sequence variant supports only connections with _leaf_ elements, i.e. elements that do not have any child elements." Before you switch to `variant sequence`, check that every step's source and target has no children. If one is a container (`cloud`, `backend`…), use its leaf children or keep `diagram`.
- Included context elements (`include cloud, ui, backend`) are fine in the `diagram` variant (docs example). In `sequence`, `include` is the way to set actor order (next section).

Source: https://likec4.dev/dsl/views/dynamic/ (LikeC4 1.61.1)

## Actor order in the sequence variant

- By default, the order in which actors first appear in the steps sets the order of the lifelines.
- An `include` predicate sets an explicit order, and it may be partial: "`include` predicate may define order partially, for the rest order will be derived based on the steps."

```likec4
dynamic view order2 {
  customer
    -> web
    -> auth
    -> web
    -> api

  // Strict order
  include
    auth,
    web,
    api
}
```

Here `auth, web, api` come first in that order; `customer` (not listed) is placed from the steps.

Source: https://likec4.dev/dsl/views/dynamic/ (LikeC4 1.61.1)

## Views shared rules that apply to dynamic views

- Named views must be unique; unnamed views cannot be referenced (so they cannot be a `navigateTo` target), but can still be exported. The name is used as the export file name and in share URLs.
- `index` is the view rendered by default; if it is not defined, LikeC4 generates it with the top-level elements. That generated view is an element view, not a dynamic one.
- Multi-line `description` can be Markdown with triple quotes.

Source: https://likec4.dev/dsl/views/ (LikeC4 1.61.1)

## Diffs and dynamic views

The 1.61.1 pages on views and dynamic views say nothing about `diff` blocks that add dynamic views. Do not claim that a `diff` can add or change a dynamic view based on these pages.

Source: https://likec4.dev/dsl/views/dynamic/ (LikeC4 1.61.1)

## Corrections to likec4-dsl

- **`<-` rendering**: likec4-dsl says a return step "Renders as dotted or dashed arrow depending on theme" and that in sequence "return arrows are dashed". The docs only say `<-` is "reverse direction, as a response"; they say nothing about line style. Do not promise dashed arrows.
- **Chains and responses**: likec4-dsl recommends one `<-` step per response hop. The docs show that a `->` chain that comes back detects the response by itself (`-> web // same as web <- api`). Both forms are valid; do not call a chain that comes back "wrong". (likec4-dsl's claim that `a <- b <- c` is a parse error is not in the docs: unverified.)
- **`exclude`**: likec4-dsl only says include predicates may be used. The docs add "`exclude` is not supported" in dynamic views.
- **Sequence limits**: likec4-dsl never mentions the leaf-only rule for `variant sequence`, nor actor ordering with `include`.
- **Rendering claims not in the docs**: "Renders with time-aligned horizontal layout" (parallel), "Timeline flows top-to-bottom (instead of left-to-right flow diagram)" and the "Flow vs Sequence" comparison table are not in the 1.61.1 docs. The docs only say that frames are drawn as nested fragments in `sequence`.
- **Nested parallel**: likec4-dsl says `parallel` "cannot nest inside another `parallel`" and suggests putting all concurrent steps in one block. The docs ban only **direct** nesting; `parallel` → `opt` → `parallel` is allowed.
- **Step body properties**: likec4-dsl lists `title`, `technology`, `description` (and says `metadata` is a parse error) inside a step body. The 1.61.1 dynamic-views page documents only `notes` and `navigateTo` there. The rest is unverified against these pages.
- **try/catch layout**: likec4-dsl's overview writes `try 'optional' {…}`, `catch`, `finally` on separate lines with titles on `try`. The docs only show `try { … } catch 'title' { … } finally { … }`, chained on closing braces, with no title on `try`. Prefer the documented form.
- **View properties**: likec4-dsl SKILL.md lists view properties "`title`, `description`, `metadata`, `link`". The docs list `title`, `description`, `tags`, `links`, `routing` and `order`, which must come before any predicates.

Source: https://likec4.dev/dsl/views/dynamic/ (LikeC4 1.61.1)
