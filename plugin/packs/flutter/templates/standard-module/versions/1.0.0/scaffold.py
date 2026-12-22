#!/usr/bin/env python3
"""Generate a CRUD module (list, detail, form) from the sample:
python3 scaffold.py <app lib folder> [spec.json] (else stdin) [--config <kit scaffold.json>]

{"module": "price_lists", "entity": "PriceList", "label": "Price lists", "permission": "priceListManagement",
 "noun": "price list",                  optional, used in UI text
 "fields": [{"name": "code", "label": "Code", "type": "string", "required": true}],
 "imports": {...}, "text": {...}}       optional, usually come from --config

The config holds what is true for every module of one repo (spec keys win over it):
{"modulesDir": "feature/private_app_shell",             under <app lib>, default "feature"
 "package": "my_app",                                    the pubspec package name
 "imports": {"package:app/common/repository/dio_api.dart": "package:my_app/core/http.dart",
             "ApiException": "HttpError"},               sample import path or name -> the repo's
 "text": {"Cancel": "Close"}}                            exact UI strings to translate

Field types: string, text, int, bool, date. The first field is the card title, so make it a string.
Business rules are not generated."""
import json
import os
import re
import sys

SAMPLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "lib", "feature", "products")
TYPES = {"string": "String", "text": "String", "int": "int", "bool": "bool", "date": "String"}
RESERVED = ("id",)
# names that collide with what the sample imports
TAKEN = set("Action Badge Banner Card Chip Color Config Divider Drawer Element Flow Form FormData Icon Image Key Material "
            "Notification Page Response Route Step Stack State Tab Table Text Theme Title Tooltip View Widget".split())


def fail(message):
    sys.exit("error: " + message)


def load(spec):
    for key in ("module", "entity", "label", "permission", "fields"):
        if not spec.get(key):
            fail("spec needs %r" % key)
    if not re.fullmatch(r"[a-z][a-z0-9]*(_[a-z0-9]+)*", spec["module"]):
        fail("module must be a snake_case folder name")
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", spec["entity"]):
        fail("entity must be PascalCase")
    if spec["entity"] in TAKEN:
        fail("entity %s is a Flutter/dio name; pick a more specific one" % spec["entity"])
    if not re.fullmatch(r"[a-z][A-Za-z0-9]*", spec["permission"]):
        fail("permission must be the lowerCamelCase constant name in PermissionCode")
    fields = []
    for field in spec["fields"]:
        name, kind = field.get("name", ""), field.get("type", "string")
        if name in RESERVED:
            continue
        if not re.fullmatch(r"[a-z][A-Za-z0-9]*", name) or kind not in TYPES:
            fail("bad field %r (types: %s)" % (field, ", ".join(TYPES)))
        label = field.get("label") or name.capitalize()
        if name in [f["name"] for f in fields]:
            fail("duplicate field %r" % name)
        if not label.isprintable():
            fail("label of %r must be one printable line" % name)
        fields.append({"name": name, "type": kind, "required": bool(field.get("required")),
                       "label": label, "Name": name[0].upper() + name[1:]})
    if not fields or fields[0]["type"] != "string":
        fail("the first field must be a string (it is the card title)")
    if not str(spec["label"]).isprintable():
        fail("label must be one printable line")
    spec["fields"] = fields
    return spec


def quote(text):
    return "'%s'" % text.replace("\\", "\\\\").replace("'", "\\'").replace("$", "\\$")


def swap(text, old, new):
    if old not in text:
        fail("scaffold is out of step with the sample: %r not found" % old[:60])
    return text.replace(old, new, 1)


def between(text, start, end, new):
    """Replace from `start` up to (not including) `end`."""
    i = text.find(start)
    j = text.find(end, i + len(start))
    if i < 0 or j < 0:
        fail("scaffold is out of step with the sample: %r not found" % start[:60])
    return text[:i] + new + text[j:]


def lines(fields, template, indent=""):
    return "".join(indent + template % f + "\n" for f in fields)


DEFAULTS = {"String": "''", "int": "0", "bool": "false"}
PARSERS = {"String": "parseString", "int": "parseInt", "bool": "parseBool"}


def model(text, fields):
    f = [dict(x, dart=TYPES[x["type"]]) for x in fields]
    for x in f:
        x["default"], x["parser"] = DEFAULTS[x["dart"]], PARSERS[x["dart"]]
    text = between(text, "  final String name;", "\n  const Product({",
                   lines(f, "final %(dart)s %(name)s;", "  "))
    text = between(text, "    this.name = '',", "  });", lines(f, "this.%(name)s = %(default)s,", "    "))
    return between(text, "      name: ApiParser", "    );\n  }",
                   lines(f, "%(name)s: ApiParser.%(parser)s(json['%(name)s']),", "      "))


def save_request(text, fields):
    f = [dict(x, dart=TYPES[x["type"]]) for x in fields]
    text = between(text, "  final String name;", "\n  const ProductSaveRequest",
                   lines(f, "final %(dart)s %(name)s;", "  "))
    text = between(text, "    required this.name,", "  });", lines(f, "required this.%(name)s,", "    "))
    body = []
    for x in f:
        value = x["name"]
        if x["type"] in ("string", "text"):
            value += ".trim()"
        elif x["type"] == "date":
            value = "%s.isEmpty ? null : %s" % (value, value)
        body.append("    '%s': %s,\n" % (x["name"], value))
    return between(text, "    'name': name.trim(),", "  };", "".join(body))


def form_controller(text, fields):
    typed = [x for x in fields if x["type"] != "bool"]
    flags = [x for x in fields if x["type"] == "bool"]
    declare = lines(typed, "final %(name)sController = TextEditingController();", "  ")
    declare += "".join("  final %s = %s.obs;\n" % (x["name"], "true" if x["name"] == "isActive" else "false")
                       for x in flags)
    text = between(text, "  final nameController", "  final isSubmitting", declare)
    fill, send = "", ""
    for x in fields:
        n, kind = x["name"], x["type"]
        if kind == "bool":
            fill += "      %s.value = item.%s;\n" % (n, n)
            send += "        %s: %s.value,\n" % (n, n)
        elif kind == "int":
            fill += "      %sController.text = item.%s.toString();\n" % (n, n)
            send += "        %s: int.tryParse(%sController.text) ?? 0,\n" % (n, n)
        else:
            fill += "      %sController.text = item.%s;\n" % (n, n)
            send += "        %s: %sController.text,\n" % (n, n)
    text = between(text, "      nameController.text", "      setStatus(ControllerStatus.success);", fill)
    text = between(text, "        name: nameController.text,", "      );\n      final String id;", send)
    return between(text, "    nameController.dispose();", "    super.onClose();",
                   lines(typed, "%(name)sController.dispose();", "    "))


def form_view(text, fields):
    pad = " " * 28
    out = ""
    for x in fields:
        label, n, kind = quote(x["label"]), x["name"], x["type"]
        req = "required: true,\n" if x["required"] else ""
        if kind == "bool":
            block = ["SwitchListTile(", "  contentPadding: EdgeInsets.zero,", "  title: const Text(%s)," % label,
                     "  value: controller.%s.value," % n,
                     "  onChanged: (value) => controller.%s.value = value," % n, "),"]
        else:
            widget = "ProductDateField" if kind == "date" else "ProductInputField"
            block = [widget + "(", "  label: %s," % label]
            if req:
                block.append("  required: true,")
            if kind == "int":
                block.append("  digitsOnly: true,")
            if kind == "text":
                block.append("  maxLines: 5,")
            block += ["  controller: controller.%sController," % n, "),"]
        out += "".join(pad + line + "\n" for line in block)
    text = between(text, pad + "ProductInputField(", pad + "if (controller.actionError", out)
    if not any(x["type"] == "date" for x in fields):
        text = swap(text, "import '../widgets/product_date_field.dart';\n", "")
    return text


def card(text, fields):
    title = fields[0]["name"]
    text = swap(text, "item.name,", "item.%s," % title)
    second = next((x for x in fields[1:] if x["type"] in ("string", "text")), None)
    if second:
        return swap(text, "item.description,", "item.%s," % second["name"])
    return between(text, "                    SizedBox(height: 6.h),", "                  ],\n                ),", "")


def detail(text, fields):
    out = ""
    for x in fields:
        n = x["name"]
        value = {"int": "item.%s.toString()" % n, "bool": "item.%s ? 'Yes' : 'No'" % n}.get(x["type"], "item." + n)
        out += "        _field(%s, %s),\n" % (quote(x["label"]), value)
    return between(text, "        _field('Name'", "      ],\n    );", out)


BUILDERS = {
    "data/models/product.dart": model,
    "data/models/product_save_request.dart": save_request,
    "presentation/controllers/product_form_controller.dart": form_controller,
    "presentation/views/product_form_view.dart": form_view,
    "presentation/widgets/product_card.dart": card,
    "presentation/widgets/product_detail_content.dart": detail,
}


class Names:
    def __init__(self, spec):
        self.module, self.E = spec["module"], spec["entity"]
        self.e = self.E[0].lower() + self.E[1:]
        self.s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", self.E).lower()
        self.noun = re.sub(r"['\\$]", "", spec.get("noun") or self.s.replace("_", " "))
        self.label = re.sub(r"['\\$]", "", spec["label"])
        self.permission = spec["permission"]

    def rename(self, text):
        """One pass, so inserted values are never renamed again; UI strings are listed before identifiers."""
        table = dict((
            ("'Products'", quote(self.label)),
            ("PermissionCode.productManagement", "PermissionCode." + self.permission),
            ("'Product list: ", "'%s list: " % self.E),
            ("Add product", "Add " + self.noun),
            ("Edit product", "Edit " + self.noun),
            ("Delete product?", "Delete %s?" % self.noun),
            ("Search products", "Search " + self.label.lower()),
            ("view products", "view " + self.label.lower()),
            ("load products", "load " + self.label.lower()),
            ("No products", "No " + self.label.lower()),
            ("the product.", "the %s." % self.noun),
            ("load the product", "load the " + self.noun),
            ("the new product", "the new " + self.noun),
            ("Product detail'", "%s detail'" % self.noun.capitalize()),
            ("Product not found.", self.noun.capitalize() + " not found."),
            ("Product updated.", self.noun.capitalize() + " updated."),
            ("Product created.", self.noun.capitalize() + " created."),
            ("Product deleted.", self.noun.capitalize() + " deleted."),
            ("products", self.module),
            ("product_", self.s + "_"),
            ("product.dart", self.s + ".dart"),
            ("Product", self.E),
            ("product", self.e),
        ))
        return re.sub("|".join(map(re.escape, table)), lambda m: table[m.group(0)], text)


def remap(text, spec):
    """Point the sample's imports and shared names at the repo's."""
    imports = spec.get("imports", {})
    package = spec.get("package", "app")

    def path(match):
        target = imports.get(match.group(1)) or match.group(1).replace("package:app/", "package:%s/" % package)
        return "import '%s';" % target

    text = re.sub(r"import '(package:app/[^']+)';", path, text)
    renames = {k: v for k, v in imports.items() if not k.startswith("package:")}
    if renames:
        # identifiers only: string literals are left as they are
        pattern = r"('(?:\\.|[^'\\\n])*')|\b(%s)\b" % "|".join(map(re.escape, renames))
        text = re.sub(pattern, lambda m: m.group(1) or renames[m.group(2)], text)
    return text


def build(spec):
    n, out = Names(spec), {}
    fields = spec["fields"]
    for cur, _, files in os.walk(SAMPLE):
        for name in files:
            if not name.endswith(".dart"):
                continue
            path = os.path.relpath(os.path.join(cur, name), SAMPLE).replace(os.sep, "/")
            if path.endswith("product_date_field.dart") and not any(f["type"] == "date" for f in fields):
                continue
            with open(os.path.join(cur, name), encoding="utf-8") as f:
                text = f.read()
            # field blocks are renamed on the sample side, then filled, so field names are never renamed
            marks = {}
            if path in BUILDERS:
                built = BUILDERS[path](text, fields)
                for i, chunk in enumerate(inserted(text, built)):
                    mark = "\0%d\0" % i
                    marks[mark] = chunk
                    built = built.replace(chunk, mark, 1)
                text = built
            text = n.rename(text)
            for mark, chunk in marks.items():
                text = text.replace(mark, chunk.replace("ProductInputField", n.E + "InputField")
                                    .replace("ProductDateField", n.E + "DateField"))
            for old, new in spec.get("text", {}).items():
                text = text.replace(quote(old), quote(new))
            out[path.replace("product", n.s)] = remap(text, spec)
    return n, out


def inserted(before, after):
    """The chunks of `after` that are not in `before`: the generated field blocks."""
    import difflib
    a, b = before.splitlines(True), after.splitlines(True)
    return ["".join(b[j1:j2]) for tag, _, _, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
            if tag in ("replace", "insert") and j2 > j1]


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
        fail("scaffold.py <app lib folder> [spec.json] [--config scaffold.json]")
    spec = read_json(argv[1] if len(argv) == 2 else None)
    for key in ("imports", "text"):
        spec[key] = {**config.get(key, {}), **spec.get(key, {})}
    spec = {**{k: v for k, v in config.items() if k not in ("imports", "text")}, **spec}
    folder = spec.get("modulesDir", "feature")
    if os.path.isabs(folder) or ".." in folder.split("/"):
        fail("modulesDir must be a folder under <app lib>")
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
    head, *rest = n.module.split("_")
    print("""left for you:
- register (registration/*.snippet.dart): PermissionCode.%(permission)s; ApiEndpoints %(e)sList/Detail/Create/Update/Delete
  with the real paths; AppRouter routes %(list)s, %(e)sCreate, %(e)sEdit, %(e)sDetail; the menu entry
- business rules the spec cannot express (validation, who may edit): only if the request has them
- run dart format on the new folder, then flutter analyze""" % {
        "permission": n.permission, "e": n.e, "list": head + "".join(w.capitalize() for w in rest)})


if __name__ == "__main__":
    main()
