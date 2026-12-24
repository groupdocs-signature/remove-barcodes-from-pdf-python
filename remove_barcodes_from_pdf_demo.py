# Topic: Remove barcodes from PDF documents - drop the UPC-A code from a product sheet, take the internal page-tracking
# codes off a contract before it is sent, clear every code from a cancelled shipping label, and remove one bin code from
# a pick list by the signature id that was saved when it was added. Uses GroupDocs.Signature for Python via .NET.
# All names, numbers and addresses in this sample are fictional.

import os
import shutil
import sys

import groupdocs.signature as gs
from groupdocs.signature import Signature
from groupdocs.signature.domain import BarcodeTypes, SignatureType
from groupdocs.signature.options import BarcodeSearchOptions

DOCS = "documents"
RESULT = "Result"

CONTRACT_ID = "CTR-2026-0042"

# The id that sign() returned when the bin code A-12-03 was added to the pick list. A warehouse system keeps it
# next to the pick list record, so the code can be removed later without searching for it.
BIN_CODE_SIGNATURE_ID = "5d3b288c-72d6-4c8d-a7fb-613db1eff2c3"


def apply_license() -> None:
    # Point this at your .lic file to remove evaluation limits.
    # Get a free temporary licence: https://purchase.groupdocs.com/temporary-license
    license_path = "REPLACE_WITH_YOUR_LICENSE_PATH"
    if os.path.exists(license_path):
        gs.License().set_license(license_path)
        print("[license] applied")
    else:
        print("[license] no licence set - running in evaluation mode")


def remove_barcodes_of_type(source_path: str, output_path: str, barcode_type) -> int:
    """
    Removes the barcodes of one symbology and keeps the others - here the UPC-A code of a product sheet that is
    only sold in Europe, where the EAN-13 code stays.

    Remarks:
        delete() saves the change into the document that was opened, so the sheet is copied to the output path
        first. search() with BarcodeSearchOptions returns every barcode, and the code is picked by comparing
        encode_type.type_name with the wanted BarcodeTypes value. The list goes to one delete() call; the returned
        DeleteResult reports the removed and the failed codes.
    """
    shutil.copyfile(source_path, output_path)
    with Signature(output_path) as signature:
        options = BarcodeSearchOptions()
        options.all_pages = True
        to_remove = [code for code in signature.search([options]).signatures
                     if code.encode_type.type_name == barcode_type.type_name]

        result = signature.delete(to_remove)
        print(f"Product sheet: {len(result.succeeded)} {barcode_type.type_name} code(s) removed, "
              f"{len(result.failed)} failed -> {output_path}")
        return len(result.succeeded)


def remove_page_tracking_barcodes(source_path: str, output_path: str, contract_id: str) -> int:
    """
    Removes the internal page-tracking barcodes from every page of a contract before it goes to the other party,
    and keeps the archive barcode on the last page.

    Remarks:
        skip_external = True makes the search return only codes that GroupDocs.Signature added, not barcodes printed
        as part of the page. The tracking codes are Code 39 and carry the contract number followed by "-P" and the
        page number; the archive code is Code 128, so it does not match and stays.
    """
    shutil.copyfile(source_path, output_path)
    with Signature(output_path) as signature:
        options = BarcodeSearchOptions()
        options.all_pages = True
        options.skip_external = True
        to_remove = [code for code in signature.search([options]).signatures
                     if code.encode_type.type_name == BarcodeTypes.CODE39.type_name
                     and (code.text or "").startswith(f"{contract_id}-P")]

        result = signature.delete(to_remove)
        for removed in result.succeeded:
            print(f"  removed page-tracking code on page {removed.page_number}")
        print(f"Contract: {len(result.succeeded)} code(s) removed, {len(result.failed)} failed -> {output_path}")
        return len(result.succeeded)


def remove_all_barcodes(source_path: str, output_path: str) -> int:
    """
    Removes the barcodes that GroupDocs.Signature added to a document - here the tracking and SSCC codes of a
    shipping label whose shipment was cancelled.

    Remarks:
        delete(SignatureType.BARCODE) needs no search first and works on all pages and symbologies in one call.
        Only barcodes that were added with sign() are removed; a code it cannot remove is listed in failed.
    """
    shutil.copyfile(source_path, output_path)
    with Signature(output_path) as signature:
        result = signature.delete(SignatureType.BARCODE)
        print(f"Shipping label: {len(result.succeeded)} code(s) removed, {len(result.failed)} failed -> {output_path}")
        return len(result.succeeded)


def remove_barcode_by_id(source_path: str, output_path: str, signature_id: str) -> bool:
    """
    Removes one barcode by the signature id that was saved when the code was added - here the bin code of a pick
    list after the bin was moved.

    Remarks:
        sign() returns each added code in SignResult.succeeded with its signature_id. An application that stores
        that id can remove the code later with delete(signature_id), without a search. The call returns True when
        a signature with that id was found and removed.
    """
    shutil.copyfile(source_path, output_path)
    with Signature(output_path) as signature:
        removed = signature.delete(signature_id)
        print(f"Pick list: barcode {signature_id} removed: {removed} -> {output_path}")
        return removed


def list_barcodes(path: str) -> int:
    """
    Prints the barcodes that are still in a document and returns how many there are.

    Remarks:
        Run it on the changed file to confirm a removal: a search with all_pages lists each remaining code with its
        page, symbology and text.
    """
    with Signature(path) as signature:
        options = BarcodeSearchOptions()
        options.all_pages = True
        found = signature.search([options]).signatures
        print(f"{os.path.basename(path)}: {len(found)} barcode(s) left")
        for code in found:
            print(f"  page {code.page_number}, {code.encode_type.type_name}: {code.text}")
        return len(found)


def main() -> int:
    os.makedirs(RESULT, exist_ok=True)
    apply_license()

    product_sheet = os.path.join(DOCS, "product-sheet-with-ean-upc.pdf")
    contract = os.path.join(DOCS, "contract-with-page-tracking.pdf")
    shipping_label = os.path.join(DOCS, "shipping-label-with-barcodes.pdf")
    pick_list = os.path.join(DOCS, "pick-list-with-warehouse-barcodes.pdf")

    for file in (product_sheet, contract, shipping_label, pick_list):
        if not os.path.exists(file):
            print(f"Missing input: {os.path.abspath(file)}", file=sys.stderr)
            return 1

    eu_product_sheet = os.path.join(RESULT, "product-sheet-without-upc.pdf")
    outgoing_contract = os.path.join(RESULT, "contract-without-page-tracking.pdf")
    cancelled_label = os.path.join(RESULT, "shipping-label-barcodes-removed.pdf")
    updated_pick_list = os.path.join(RESULT, "pick-list-without-bin-code.pdf")

    upc_removed = remove_barcodes_of_type(product_sheet, eu_product_sheet, BarcodeTypes.UPCA)
    tracking_removed = remove_page_tracking_barcodes(contract, outgoing_contract, CONTRACT_ID)
    label_codes_removed = remove_all_barcodes(shipping_label, cancelled_label)
    bin_code_removed = remove_barcode_by_id(pick_list, updated_pick_list, BIN_CODE_SIGNATURE_ID)

    print()
    left_on_sheet = list_barcodes(eu_product_sheet)
    left_on_contract = list_barcodes(outgoing_contract)
    left_on_label = list_barcodes(cancelled_label)
    left_on_pick_list = list_barcodes(updated_pick_list)

    ok = (upc_removed == 1 and left_on_sheet == 1
          and tracking_removed == 2 and left_on_contract == 1
          and label_codes_removed == 2 and left_on_label == 0
          and bin_code_removed and left_on_pick_list == 2)
    print()
    print("All barcodes were removed as expected." if ok else "Unexpected result - check the lines above.")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
