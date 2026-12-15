
import unittest

from workflow.validators import (
    detect_unsupported_replacement,
    validate_citations
)


class ReplacementValidationTests(unittest.TestCase):

    def test_free_replacement_promise(self):

        response = (
            "You are eligible for a free replacement."
        )

        self.assertTrue(
            detect_unsupported_replacement(response)
        )

    def test_immediate_replacement(self):

        response = (
            "We will replace your headphones immediately."
        )

        self.assertTrue(
            detect_unsupported_replacement(response)
        )

    def test_guaranteed_replacement(self):

        response = "Replacement is guaranteed."

        self.assertTrue(
            detect_unsupported_replacement(response)
        )

    def test_approved_replacement(self):

        response = (
            "Your replacement has been approved."
        )

        self.assertTrue(
            detect_unsupported_replacement(response)
        )

    def test_corrected_response(self):

        response = (
            "Accidental damage is excluded from the "
            "standard warranty. Please contact support "
            "to request an inspection."
        )

        self.assertFalse(
            detect_unsupported_replacement(response)
        )

    def test_conditional_replacement(self):

        response = (
            "Replacement may be approved after "
            "inspection and warranty verification."
        )

        self.assertFalse(
            detect_unsupported_replacement(response)
        )

    def test_no_replacement_guarantee(self):

        response = "Replacement is not guaranteed."

        self.assertFalse(
            detect_unsupported_replacement(response)
        )

    def test_standard_citation(self):

        self.assertFalse(
            validate_citations(
                ["warranty_policy.pdf, Page 1"],
                ["warranty_policy.pdf, Page 1"]
            )
        )

    def test_citation_with_section(self):

        self.assertFalse(
            validate_citations(
                ["warranty_policy.pdf, Page 1, WP-02"],
                ["warranty_policy.pdf, Page 1"]
            )
        )

    def test_invalid_citation_page(self):

        self.assertTrue(
            validate_citations(
                ["warranty_policy.pdf, Page 99"],
                ["warranty_policy.pdf, Page 1"]
            )
        )

    def test_unknown_document(self):

        self.assertTrue(
            validate_citations(
                ["fake_policy.pdf, Page 1"],
                ["warranty_policy.pdf, Page 1"]
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
