#!/usr/bin/env python3
"""Generate a CRUD list module from the sample:
python3 scaffold.py <app src folder> [spec.json] (else stdin) [--config <kit scaffold.json>]

{"module": "price-lists", "entity": "PriceList", "label": "Price lists", "permission": "PRICE_LISTS",
 "endpoint": "/price-lists",            optional, default "/<module>"
 "noun": "price list",                  optional, used in UI text
 "active": true,                        isActive flag: filter, status cell, switch
 "fields": [{"name": "code", "label": "Code", "type": "string", "required": true}],
 "imports": {...}, "text": {...}}       optional, usually come from --config

The config holds what is true for every module of one repo (spec keys win over it):
{"modulesDir": "features",                             under <app src>, default "modules"
 "alias": "@/",                                        replaces "~/" in imports
 "imports": {"~/config/dayjs": "@/lib/dayjs",          sample path -> real path
             "customAxios": {"from": "@/lib/http", "name": "http", "default": false}},
                                                       sample name -> real export (every key optional)
 "text": {"Cancel": "Close"}}                          exact UI strings to translate

Field types: string, text, int, money, date, boolean. Files that do not depend on fields are the sample
renamed; the others are written here in the sample's shape. Business rules are not generated."""
import json
import os
import re
import sys

SAMPLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "modules", "products")
TYPES = ("string", "text", "int", "money", "date", "boolean")


def fail(message):
    sys.exit("error: " + message)


def load(spec):
    for key in ("module", "entity", "label", "permission", "fields"):
        if not spec.get(key):
            fail("spec needs %r" % key)
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", spec["module"]):
        fail("module must be a kebab-case folder name")
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", spec["entity"]):
        fail("entity must be PascalCase")
    if not re.fullmatch(r"[A-Z][A-Z0-9_]*", spec["permission"]):
        fail("permission must be UPPER_CASE")
    fields = []
    for field in spec["fields"]:
        name, kind = field.get("name", ""), field.get("type", "string")
        if name in ("id", "isActive"):
            continue
        if not re.fullmatch(r"[a-z][A-Za-z0-9]*", name) or kind not in TYPES:
            fail("bad field %r (types: %s)" % (field, ", ".join(TYPES)))
        label = field.get("label") or name.capitalize()
        fields.append({"name": name, "type": kind, "required": bool(field.get("required")) or kind == "boolean",
                       "label": label.replace('"', "'"), "pascal": name[0].upper() + name[1:]})
    if not fields:
        fail("spec needs at least one field besides id and isActive")
    spec["fields"] = fields
    return spec


class Names:
    def __init__(self, spec):
        self.module = spec["module"]
        self.E = spec["entity"]
        self.e = self.E[0].lower() + self.E[1:]
        self.K = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", self.E).upper()
        self.noun = spec.get("noun") or self.K.lower().replace("_", " ")
        self.label = spec["label"].replace('"', "'")
        self.permission = spec["permission"]
        self.endpoint = spec.get("endpoint") or "/" + self.module

    def rename(self, text):
        """One pass, so inserted values are never renamed again; UI strings are listed before identifiers."""
        table = dict((
            ('"Products"', json.dumps(self.label, ensure_ascii=False)),
            ('const baseUrl = "/products"', 'const baseUrl = "%s"' % self.endpoint),
            ('["products", "list"', '["%s", "list"' % self.module),
            ("PERMISSION_CODES.PRODUCTS", "PERMISSION_CODES." + self.permission),
            ("Add product", "Add " + self.noun),
            ("Edit product", "Edit " + self.noun),
            ("Search products", "Search " + self.label.lower()),
            ("Product not found.", self.noun.capitalize() + " not found."),
            ("view products.", "view %s." % self.label.lower()),
            ("the product list", "the %s list" % self.noun),
            ("${count} products", "${count} " + self.label.lower()),
            ("Product", self.E),
            ("PRODUCT", self.K),
            ("product", self.e),
        ))
        return re.sub("|".join(map(re.escape, table)), lambda m: table[m.group(0)], text)


def sample(path):
    with open(os.path.join(SAMPLE, path), encoding="utf-8") as f:
        return f.read()


def drop(text, old):
    if old not in text:
        fail("scaffold is out of step with the sample: %r not found" % old)
    return text.replace(old, "", 1)


IMPORT = re.compile(r'^import\s+(type\s+)?([^;"\']*?)\s+from\s+"(~/[^"]+)";\n', re.M)


def remap(text, spec):
    """Point the sample's `~/` imports at the repo's real paths, export names and default/named kind."""
    imports, alias, renames = spec.get("imports", {}), spec.get("alias", "~/"), {}

    def statement(match):
        kind, clause, path = match.group(1) or "", match.group(2), match.group(3)
        braces = re.search(r"\{([^}]*)\}", clause)
        bindings = [(part.split()[-1], True, part.startswith("type ")) for part in
                    (p.strip() for p in (braces.group(1).split(",") if braces else [])) if part]
        default = re.sub(r"\{[^}]*\}", "", clause).strip(" ,\n")
        if default:
            bindings.insert(0, (default, False, False))
        target = imports.get(path) or (alias + path[2:])
        out = {}
        for local, named, typed in bindings:
            entry = imports.get(local) or {}
            name = entry.get("name", local)
            if name != local:
                renames[local] = name
            is_default = entry.get("default", not named)
            item = ("type " if typed else "") + name
            out.setdefault(entry.get("from", target), [[], []])[0 if is_default else 1].append(item)
        lines = []
        for source, (defaults, names) in out.items():
            parts = defaults + (["{ %s }" % ", ".join(names)] if names else [])
            lines.append('import %s%s from "%s";\n' % (kind, ", ".join(parts), source))
        return "".join(lines)

    text = IMPORT.sub(statement, text)
    text = re.sub(r'^import "~/([^"]+)";',
                  lambda m: 'import "%s";' % (imports.get("~/" + m.group(1)) or alias + m.group(1)), text, flags=re.M)
    if renames:
        # identifiers only: string literals are left as they are
        pattern = r'("(?:\\.|[^"\\\n])*")|\b(%s)\b' % "|".join(map(re.escape, renames))
        text = re.sub(pattern, lambda m: m.group(1) or renames[m.group(2)], text)
    return text


def translate(text, table):
    """Exact UI strings: quoted, between tags, or alone on a JSX line."""
    for old, new in table.items():
        text = text.replace('"%s"' % old, json.dumps(new, ensure_ascii=False)).replace(">%s<" % old, ">%s<" % new)
        text = re.sub(r"(?m)^(\s*)%s$" % re.escape(old), lambda m: m.group(1) + new, text)
    return text


def blank(field):
    """`?? undefined` for values the backend may send as null."""
    return "" if field["required"] else " ?? undefined"


def schema_rule(f):
    name, label, kind, req = f["name"], f["label"], f["type"], f["required"]
    if kind in ("string", "text"):
        rule = ('z.string({ error: "Enter %s" }).trim().min(1, "Enter %s")' % (label.lower(), label.lower())
                if req else "z.string().trim().optional()")
    elif kind in ("int", "money"):
        rule = ('z.int({ error: "%s must be a whole number" }).nonnegative("%s must be 0 or more")' % (label, label)
                + ("" if req else ".optional()"))
    elif kind == "date":
        rule = 'z.iso.date({ error: "Pick a valid %s" })%s' % (label.lower(), "" if req else ".optional()")
    else:
        rule = "z.boolean()"
    return "    %s: %s," % (name, rule)


def types(spec, n):
    ts = {"string": "string", "text": "string", "date": "string", "int": "number", "money": "number",
          "boolean": "boolean"}
    lines = ["  %s: %s%s;" % (f["name"], ts[f["type"]], "" if f["required"] else " | null") for f in spec["fields"]]
    if spec.get("active"):
        lines.append("  isActive: boolean;")
    return "export interface %sRecord {\n  id: string;\n%s\n}\n" % (n.E, "\n".join(lines))


def schemas(spec, n):
    rules = [schema_rule(f) for f in spec["fields"]]
    active = spec.get("active")
    if active:
        rules.append("    isActive: z.boolean(),")
    return """import { z } from "zod";
import type { InfinitePayload } from "~/types/response";

export const %(e)sListFilterSchema = z.object({
  keyword: z.string().optional(),%(filter)s
});

export type %(E)sListFilters = z.infer<typeof %(e)sListFilterSchema>;

export type %(E)sListParams = InfinitePayload<%(E)sListFilters>;

export const %(e)sSchema = z.intersection(
  z.object({
%(rules)s
  }),
  z.discriminatedUnion("__variant", [
    z.object({
      __variant: z.literal("create"),
    }),
    z.object({
      __variant: z.literal("update"),
      id: z.string(),
    }),
  ]),
);

export type %(E)sSchema = z.infer<typeof %(e)sSchema>;
export type Create%(E)sSchema = %(E)sSchema & { __variant: "create" };
export type Update%(E)sSchema = %(E)sSchema & { __variant: "update" };
""" % {"e": n.e, "E": n.E, "rules": "\n".join(rules),
       "filter": "\n  isActive: z.boolean().optional()," if active else ""}


def constants(spec, n):
    if not spec.get("active"):
        return "export const %s_LABEL = %s;\n" % (n.K, json.dumps(n.label, ensure_ascii=False))
    return n.rename(drop(sample("constants.ts"), "export const BUSINESS_UTC_OFFSET_HOURS = 7;\n"))


def columns(spec, n):
    imports, cells = ['import ColumnContent from "~/components/table/column-content";'], []
    for f in spec["fields"]:
        kind, content, width = f["type"], "value", 160
        if kind == "money":
            content, align = "formatNullableCurrency(value)", "right"
            imports.append('import { formatNullableCurrency } from "~/utils/format-currency";')
        elif kind == "date":
            content, width = "formatDisplayDate(value)", 140
            imports.append('import { formatDisplayDate } from "~/utils/format-date";')
        elif kind == "boolean":
            content, width = 'value ? "Yes" : "No"', 100
        align = "right" if kind in ("money", "int") else ""
        cells.append("""  {
    title: "%s",
    dataIndex: "%s",
%s    width: %d,
    render: (value: %sRecord["%s"]) => (
      <ColumnContent width={%d} content={%s} />
    ),
  },
""" % (f["label"], f["name"], '    align: "right",\n' if align else "", width, n.E, f["name"], width, content))
    if spec.get("active"):
        imports.append('import %sActiveCell from "./active-cell";' % n.E)
        cells.append("""  {
    title: "Active",
    dataIndex: "isActive",
    align: "center",
    width: 100,
    render: (_value: %(E)sRecord["isActive"], record) => (
      <%(E)sActiveCell record={record} />
    ),
  },
""" % {"E": n.E})
    return """import type { ColumnsType } from "antd/es/table";
%s
import type { %sRecord } from "../../types";
import %sActions from "./actions";

export const %sColumns: ColumnsType<%sRecord> = [
  {
    title: "#",
    key: "rowNumber",
    align: "center",
    width: 64,
    render: (_value, _record, index) => index + 1,
  },
%s  {
    title: "Actions",
    key: "actions",
    align: "center",
    fixed: "right",
    width: 90,
    render: (_value, record) => <%sActions record={record} />,
  },
];
""" % ("\n".join(dict.fromkeys(imports)), n.E, n.E, n.e, n.E, "".join(cells), n.E)


def actions(n):
    text = sample("components/ProductTable/actions.tsx")
    text = drop(text, 'import { canEditProduct } from "../../utils/product-rules";\n')
    return n.rename(drop(text, " || !canEditProduct(record)"))


def active_cell(spec, n):
    values = "".join("      %s: record.%s%s,\n" % (f["name"], f["name"], blank(f)) for f in spec["fields"])
    return """import { Switch } from "antd";
import { use%(E)sMutations } from "../../hooks/mutations";
import { use%(E)sPermissions } from "../../hooks/use%(E)sPermissions";
import type { %(E)sRecord } from "../../types";
import %(E)sStatusBadge from "../%(E)sStatusBadge";

type Props = {
  record: %(E)sRecord;
};

export default function %(E)sActiveCell({ record }: Props) {
  const { canUpdate } = use%(E)sPermissions();
  const { update } = use%(E)sMutations();

  if (!canUpdate) {
    return <%(E)sStatusBadge isActive={record.isActive} />;
  }

  const handleChange = (nextActive: boolean) => {
    update.mutate({
      __variant: "update",
      id: record.id,
%(values)s      isActive: nextActive,
    });
  };

  return (
    <Switch
      checked={record.isActive}
      disabled={update.isPending}
      loading={update.isPending}
      onChange={handleChange}
      aria-label="Active"
    />
  );
}
""" % {"E": n.E, "values": values}


def switches(spec):
    return [f for f in spec["fields"] if f["type"] == "boolean"] + (
        [{"name": "isActive", "pascal": "Active", "label": "Active"}] if spec.get("active") else [])


def modify(spec, n):
    antd, form, imports, controls = ["Button", "Flex"], ["Form", "FormGroup", "type FormRef"], [], []
    for f in spec["fields"]:
        kind, label = f["type"], f["label"]
        if kind == "boolean":
            continue
        if kind == "string":
            antd.append("Input")
            control = '        <Input aria-label="%s" />\n' % label
        elif kind == "text":
            antd.append("Input")
            control = '        <Input.TextArea aria-label="%s" rows={3} />\n' % label
        elif kind == "int":
            antd.append("InputNumber")
            control = '        <InputNumber aria-label="%s" min={0} precision={0} className="w-full" />\n' % label
        elif kind == "money":
            imports.append('import MoneyInput from "~/components/input/money-input";')
            control = """        <MoneyInput
          aria-label="%s"
          min={0}
          precision={0}
          step={1}
          controls={false}
        />\n""" % label
        else:
            form.append("FormDatePicker")
            control = '        <FormDatePicker aria-label="%s" />\n' % label
        controls.append('      <FormGroup<%sSchema> name="%s" label="%s"%s>\n%s      </FormGroup>\n'
                        % (n.E, f["name"], label, " isRequired" if f["required"] else "", control))
    for s in switches(spec):
        imports.append('import %s%sSwitch from "./%s%sSwitch";' % (n.E, s["pascal"], n.E, s["pascal"]))
        controls.append("""      <FormGroup<%sSchema>
        name="%s"
        label="%s"
        getValueFromEvent={(checked) => Boolean(checked)}
      >
        <%s%sSwitch />
      </FormGroup>\n""" % (n.E, s["name"], s["label"], n.E, s["pascal"]))
    edit = ["        id: initialData.id,"]
    edit += ["        %s: initialData.%s%s," % (f["name"], f["name"], blank(f)) for f in spec["fields"]]
    create = ["      %s: false," % f["name"] for f in spec["fields"] if f["type"] == "boolean"]
    if spec.get("active"):
        edit.append("        isActive: initialData.isActive,")
        create.append("      isActive: true,")
    text = sample("components/ProductModify/ProductModify.tsx")
    start, end = text.index("export default function"), text.index("  useEffect(() => {")
    body = text[start:end]
    body_end = text[text.index("  if (isEdit && !initialData)"):text.index('      <FormGroup<ProductSchema>')]
    footer = text[text.index('      <Flex justify="end"'):]
    reset = """  useEffect(() => {
    if (isEdit && initialData) {
      formRef.current?.reset({
        __variant: "update",
%s
      });
      return;
    }

    formRef.current?.reset({
      __variant: "create",%s
    });
  }, [isEdit, initialData]);

""" % ("\n".join(edit), "".join("\n" + line for line in create))
    antd = sorted(set(antd))
    head = """import { zodResolver } from "@hookform/resolvers/zod";
import { useQueryClient } from "@tanstack/react-query";
import { %s } from "antd";
import { useEffect, useLayoutEffect, useRef } from "react";
import { %s } from "~/components/form";
%simport useParamModal from "~/components/modal/param-modal/context";
import { SEARCH_PARAMS } from "~/constants/search-params";
import { useProductMutations } from "../../hooks/mutations";
import { findProductInListCache } from "../../hooks/queries";
import { useProductParams } from "../../hooks/useProductParams";
import { productSchema, type ProductSchema } from "../../schemas";
""" % (", ".join(antd), ", ".join(dict.fromkeys(form)),
       "".join(line + "\n" for line in imports if "~/" in line))
    local = "".join(line + "\n" for line in imports if "~/" not in line)
    return (n.rename(head) + local + "\n" + n.rename(body) + reset + n.rename(body_end)
            + "".join(controls) + n.rename(footer))


def build(spec):
    n, active = Names(spec), spec.get("active")
    P, E = "Product", n.E
    out = {"types/index.ts": types(spec, n), "schemas.ts": schemas(spec, n), "constants.ts": constants(spec, n)}
    renamed = ["api/index.ts", "hooks/queries/index.ts", "hooks/mutations/index.ts", "hooks/useProductPermissions.ts",
               "components/CreateButton.tsx", "components/ProductTable/index.tsx",
               "components/ProductModify/index.tsx", "pages/ProductPage.tsx", "index.tsx"]
    if active:
        renamed += ["components/ProductActiveSelectParam.tsx", "components/ProductStatusBadge.tsx"]
    for path in renamed:
        out[path.replace(P, E)] = n.rename(sample(path))
    params, toolbar = sample("hooks/useProductParams.ts"), sample("components/ProductToolbar.tsx")
    if not active:
        for old in ('import { ProductActiveFilter } from "../constants";\n',
                    "    isActive: withDefault(StringParam, ProductActiveFilter.All),\n",
                    """  const isActive =
    query.isActive === ProductActiveFilter.All
      ? undefined
      : query.isActive === ProductActiveFilter.Active;

""",
                    "    isActive,\n",  # in filters
                    "    isActive,\n"):  # in the returned singles
            params = drop(params, old)
        toolbar = drop(toolbar, 'import ProductActiveSelectParam from "./ProductActiveSelectParam";\n')
        toolbar = drop(toolbar, "      <ProductActiveSelectParam clearParams={CLEAR_PARAMS_ON_FILTER_CHANGE} />\n")
    out["hooks/use%sParams.ts" % E] = n.rename(params)
    out["components/%sToolbar.tsx" % E] = n.rename(toolbar)
    out["components/%sTable/columns.tsx" % E] = columns(spec, n)
    out["components/%sTable/actions.tsx" % E] = actions(n)
    if active:
        out["components/%sTable/active-cell.tsx" % E] = active_cell(spec, n)
    for s in switches(spec):
        text = sample("components/ProductModify/ProductActiveSwitch.tsx")
        text = text.replace("ProductActiveSwitch", E + s["pascal"] + "Switch")
        out["components/%sModify/%s%sSwitch.tsx" % (E, E, s["pascal"])] = text.replace('"Active"', '"%s"' % s["label"])
    out["components/%sModify/%sModify.tsx" % (E, E)] = modify(spec, n)
    for path, text in out.items():
        out[path] = remap(translate(text, spec.get("text", {})), spec)
    return n, out


def read_json(path):
    try:
        if path is None:
            return json.load(sys.stdin)
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        fail("cannot read %s: %s" % (path or "the spec", e))


def main():
    argv, config = sys.argv[1:], {}
    if "--config" in argv:
        i = argv.index("--config")
        if i + 1 >= len(argv):
            fail("--config needs a file")
        config = read_json(argv[i + 1])
        del argv[i:i + 2]
    if len(argv) not in (1, 2):
        fail("scaffold.py <app src folder> [spec.json] [--config scaffold.json]")
    spec = read_json(argv[1] if len(argv) == 2 else None)
    for key in ("imports", "text"):
        spec[key] = {**config.get(key, {}), **spec.get(key, {})}
    spec = {**{k: v for k, v in config.items() if k not in ("imports", "text")}, **spec}
    folder = spec.get("modulesDir", "modules")
    if os.path.isabs(folder) or ".." in folder.split("/"):
        fail("modulesDir must be a folder under <app src>")
    n, files = build(load(spec))
    target = os.path.join(argv[0], folder, n.module)
    if not os.path.isdir(argv[0]):
        fail("no such folder: " + argv[0])
    if os.path.exists(target):
        fail(target + " already exists; scaffold never overwrites")
    for path, text in files.items():
        full = os.path.join(target, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)
    print("wrote %d files in %s (no need to read them back)" % (len(files), target))
    print("""left for you:
- register: permission code %(p)s; route path + menu leaf {key: "%(m)s", label: "%(l)s", permissionCode}; lazy route
  `%(m)s/*` -> %(d)s/%(m)s (copy the lines of a sibling module)
- business rules the spec cannot express (utils/, validation, who may edit): only if the request has them
- run the typecheck""" % {"p": n.permission, "m": n.module, "l": n.label, "d": folder})


if __name__ == "__main__":
    main()
