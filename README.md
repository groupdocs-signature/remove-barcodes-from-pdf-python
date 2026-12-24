# Removing Barcodes from PDF Documents in Python

[![Product Page](https://img.shields.io/badge/Product%20Page-2865E0?style=for-the-badge&logo=appveyor&logoColor=white)](https://products.groupdocs.com/signature/python-net/)
[![Docs](https://img.shields.io/badge/Docs-2865E0?style=for-the-badge&logo=Hugo&logoColor=white)](https://docs.groupdocs.com/signature/python-net/)
[![Blog](https://img.shields.io/badge/Blog-2865E0?style=for-the-badge&logo=WordPress&logoColor=white)](https://blog.groupdocs.com/categories/groupdocs.signature-product-family/)
[![Free Support](https://img.shields.io/badge/Free%20Support-2865E0?style=for-the-badge&logo=Discourse&logoColor=white)](https://forum.groupdocs.com/c/signature/13)
[![Temporary License](https://img.shields.io/badge/Temporary%20License-2865E0?style=for-the-badge&logo=rocket&logoColor=white)](https://purchase.groupdocs.com/temp-license/100124)

## Introduction

`remove-barcodes-from-pdf-python` is a runnable Python demo that takes barcode signatures back out
of PDF files with GroupDocs.Signature for Python via .NET - one symbology while the rest stay,
a filtered set chosen by payload, the added codes all at once, or a single code addressed by the
id that was stored when it was written. Four documents from a warehouse and retail workflow drive
it, and each removal is proved by a second search of the file that was written.

## Use Case Scenarios

- **A product leaves one market**: a retail sheet carries an EAN-13 and a UPC-A code; the sheet
  goes on being sold in Europe, so the UPC-A has to go and the EAN-13 has to stay.
- **An internal code must not reach the other party**: page-tracking codes added for the review
  round are removed before the contract is sent out, while the archive code survives.
- **A shipment is cancelled**: the label is kept for the record, but every code on it is cleared so
  no scanner can act on it again.
- **A bin is moved**: the warehouse system saved the signature id of the bin code, so that one code
  is removed later without a search.

## The Problem

Barcodes are written into a document for a purpose that expires. The sheet is re-targeted, the
contract leaves the building, the shipment is cancelled, the bin is renumbered - and the code on
the page now says something untrue. Reprinting the document is rarely an option: the file is the
record, it has been filed under its number, and re-rendering it loses whatever else was added to
it after it was produced.

That leaves the awkward part. A page can hold several codes of different symbologies, and only some
of them are meant to go. A code the library wrote and a code that was part of the page artwork look
the same to a reader and behave very differently to an API. And an application that wants to remove
exactly the code it added a month ago has to be able to name it.

### Common Challenges

- Telling two codes apart when both are barcodes on the same page.
- Removing a symbology without touching its neighbour.
- Knowing whether a code can be removed at all, before the removal silently does nothing.
- Keeping the original file intact while the changed copy is written.

## The Solution

`Signature.delete` accepts one signature or a list, a signature type or a list of types, an id or a
list of ids, so the four scenarios above are four calls rather than four algorithms. What a barcode
search hands back carries `page_number`, `encode_type` and `text`, which is enough to express a
rule against the payload instead of against coordinates.

One behaviour sits under every removal and is easy to walk past:

```python
shutil.copyfile(source_path, output_path)
with Signature(output_path) as signature:
```

`delete()` writes into the document that is open and takes no output path. Open the original and
the original is what changes, so each method that deletes copies first and opens the copy. The
symbology is matched through `encode_type.type_name`, and the names the library prints are not the
names on the packaging: UPC-A reads back as `UPCA`, Code 39 as `Code39`, Code 128 as `Code128`,
EAN-13 as `EAN13`, ITF-14 as `ITF14`.

## Implementation Workflow

1. Copy the source document to the output path and open the copy.
2. Search with `BarcodeSearchOptions(all_pages=True)` when the removal needs a filter, and add
   `skip_external = True` when only library-added codes should be considered.
3. Build the list with a comprehension over `encode_type.type_name`, `text`, or both.
4. Call `delete()` with the list, a `SignatureType`, or the stored signature id.
5. Search the written file again and count what is left.

## Requirements

- **Python 3.5-3.14** with pip (the package's supported range; this sample was run on 3.13)
- **Package** - `groupdocs-signature-net` 26.12.0, the only line in `requirements.txt`
- **Documents** - PDFs carrying barcodes that were added through the library
- **Licence** - optional; evaluation mode accepts documents of up to 2 pages

## Quick Start

```bash
pip install -r requirements.txt
python remove_barcodes_from_pdf_demo.py
```

Four documents are written to `Result/`, then read back and counted. To use a licence, replace
`REPLACE_WITH_YOUR_LICENSE_PATH` in `apply_license()` with the path to your `.lic` file. Without a
licence the counts are the same, but barcode text is partly masked and every changed file gets an
evaluation text. On Linux, install ICU and fontconfig first, as the
[system requirements](https://docs.groupdocs.com/signature/python-net/system-requirements/) describe.

## Project Structure

```
remove-barcodes-from-pdf-python/
|
├── remove_barcodes_from_pdf_demo.py           five methods plus main()
├── requirements.txt                           groupdocs-signature-net 26.12.0
├── LICENSE                                    MIT License
├── .gitignore                                 keeps Result/ and *.lic out of git
├── .gitattributes                             PDFs as binary
└── documents/
    ├── product-sheet-with-ean-upc.pdf         retail sheet, EAN-13 and UPC-A
    ├── contract-with-page-tracking.pdf        two pages, tracking codes plus archive code
    ├── shipping-label-with-barcodes.pdf       parcel label, tracking and SSCC codes
    └── pick-list-with-warehouse-barcodes.pdf  ITF-14, order code, bin code
```

`Result/` is written by every run and is gitignored.

## Practical Examples

### Use Case: a retail sheet drops the code for one market

**When to Use:** several symbologies share a page and the rule is about the symbology, not the
position.

```python
options = BarcodeSearchOptions()
options.all_pages = True
to_remove = [code for code in signature.search([options]).signatures
             if code.encode_type.type_name == barcode_type.type_name]

result = signature.delete(to_remove)
print(f"Product sheet: {len(result.succeeded)} {barcode_type.type_name} code(s) removed, "
      f"{len(result.failed)} failed -> {output_path}")
```

**What This Solves:** the symbology is read from the found code rather than assumed, so the method
takes any `BarcodeTypes` value and the caller decides which one leaves. The run prints
`1 UPCA code(s) removed, 0 failed`, and the verification search afterwards finds the EAN-13
`200123400002` still on page 1.

**Real-World Application:** one product data sheet serves several regions, and the regional edition
is produced by removing what does not belong there.

### Use Case: tracking codes come off before the contract is sent

**When to Use:** the codes to remove were added by your own application and carry a payload that
identifies them.

```python
options.skip_external = True
to_remove = [code for code in signature.search([options]).signatures
             if code.encode_type.type_name == BarcodeTypes.CODE39.type_name
             and (code.text or "").startswith(f"{contract_id}-P")]

result = signature.delete(to_remove)
for removed in result.succeeded:
    print(f"  removed page-tracking code on page {removed.page_number}")
```

**What This Solves:** two conditions, one comprehension. `skip_external = True` keeps the search to
codes GroupDocs.Signature added, and the payload prefix `CTR-2026-0042-P` separates the per-page
tracking codes from the Code 128 archive code, which does not match and stays. The run reports both
pages by number and then finds `Code128: ARCH-CTR-2026-0042` left on page 2.

**Real-World Application:** review-round artefacts that are useful internally and wrong in a copy
that leaves the company.

### Use Case: a cancelled shipment, everything cleared

**When to Use:** nothing on the document should remain scannable and no filter is needed.

```python
result = signature.delete(SignatureType.BARCODE)
print(f"Shipping label: {len(result.succeeded)} code(s) removed, "
      f"{len(result.failed)} failed -> {output_path}")
```

**What This Solves:** no search, no list - one call for the codes added with `sign()`, on all pages
and in all symbologies. Check `failed` and search again: an added code the call could not remove is
listed there, and a search followed by a list delete can take it off. Note the enum spelling -
`SignatureType.BARCODE`, upper case, where the C# API writes `SignatureType.Barcode`. The label's
two codes come off together and the verification search returns zero.

**Real-World Application:** a cancelled or superseded label that is kept for the audit trail but
must not be actionable.

### Use Case: one code, addressed by the id that was stored

**When to Use:** the application that added the code kept its id and wants that code gone, with no
search and no ambiguity.

```python
removed = signature.delete(signature_id)
print(f"Pick list: barcode {signature_id} removed: {removed} -> {output_path}")
```

**What This Solves:** `sign()` returns every added code in `SignResult.succeeded` with its
`signature_id`. A system that files that id next to its own record can come back later and remove
exactly that code - here `5d3b288c-72d6-4c8d-a7fb-613db1eff2c3`, the bin code of the pick list.
The call returns `True` when a signature with the id was found and removed, and the other two codes
on the page are untouched.

**Real-World Application:** a warehouse or document service that owns the record and therefore owns
the id.

### Use Case: prove the file is clean

**When to Use:** after any removal - the document itself is the only statement worth having.

```python
found = signature.search([options]).signatures
print(f"{os.path.basename(path)}: {len(found)} barcode(s) left")
for code in found:
    print(f"  page {code.page_number}, {code.encode_type.type_name}: {code.text}")
```

**What This Solves:** the same search that drove the filters also reports the outcome, and `main()`
checks each count: one code left on the sheet, one on the contract, none on the label, two on the
pick list. A removal that reported success and changed nothing shows up here and nowhere else.

**Real-World Application:** the line a service writes into its own log when it hands the changed
file back.

## Can every barcode be removed?

No. Only codes added through the library's own `sign()` are removable. A code that belongs to the
page artwork - printed by a report writer, baked into a label template, or part of a scan - was
never a signature, and a default search can still return it with no signature id. Set
`skip_external = True` to keep the search to library-added codes.

For page artwork, a list delete reports the code in `failed`, while a delete by type skips it
without a word.

Removal is also not redaction. In a PDF, `delete()` appends the change as an incremental update, so
the earlier revision - removed code included - stays inside the file and can be recovered from it.
Use it to change what the page shows and what a search returns, not to erase data.

## Benefits

**No re-render.** A removal appends a small update and leaves the rest of the content as it was, so
whatever was added to the document after it was produced stays, and the original source is not
needed.

**The rules read like the requirement.** "Every Code 39 code whose text starts with the contract
number, page suffix included" is one comprehension, and a reviewer can check it without running it.

**Four ways in, one API.** Type, filter, signature type and id are the same `delete()` method, so
choosing between them is a question about the data, not about the library.

**The outcome is measurable.** I would run the listing in a service too, not only in this demo: it
reads the written file, while a return value only describes the call.

## Related Use Cases and Resources

If you are removing codes a workflow no longer needs, or writing the step that added them, these
resources carry the detail:

* **How to Remove Barcodes from PDF Documents in Python - 5 Tutorials** - the step-by-step guide to
  this repository, with the full method bodies:
  [Read the article](https://docs.groupdocs.com/signature/python-net/use-cases/remove-barcodes-from-pdf/)

* **Stop Rebuilding a PDF Just to Drop One Barcode: Remove It in Python** - the same build in
  article form, scenario first:
  [Read the article](https://blog.groupdocs.com/signature/remove-barcodes-from-pdf-python-net/)

* **How to Add Barcodes to Shipping, Retail and Warehouse PDFs in Python** - the companion sample
  that writes the codes this one removes, including the stored signature id:
  [Read the article](https://docs.groupdocs.com/signature/python-net/use-cases/barcodes-on-pdf-shipping-retail-warehouse/)

* **Delete Barcode Signatures from Documents** - the delete API reference for Python:
  [Read the article](https://docs.groupdocs.com/signature/python-net/delete-barcode-signatures-from-documents/)

* **Delete Signatures of the Certain Type** - what a type-wide delete does and does not cover:
  [Read the article](https://docs.groupdocs.com/signature/python-net/delete-signatures-of-the-certain-type/)

## Keywords

`remove barcode pdf python`, `delete barcode python`, `groupdocs signature python`,
`barcodesearchoptions`, `skip_external`, `delete by signature id`, `signaturetype.barcode`,
`deleteresult`, `upca`, `code 39`, `code 128`, `ean13`, `itf14`, `page tracking barcode`,
`cancelled shipping label`, `pick list bin code`, `retail product sheet`, `encode_type`,
`all_pages`, `python via .net`, `barcode removal`, `pdf cleanup`
