from __future__ import annotations

import re
import sys
from datetime import (
    date,
    datetime,
    time
)
from decimal import Decimal
from enum import Enum
from typing import (
    Any,
    ClassVar,
    Literal,
    Optional,
    Union
)

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    RootModel,
    SerializationInfo,
    SerializerFunctionWrapHandler,
    field_validator,
    model_serializer
)


metamodel_version = "1.12.0"
version = "dev"


class ConfiguredBaseModel(BaseModel):
    model_config = ConfigDict(
        serialize_by_alias = True,
        validate_by_name = True,
        validate_assignment = True,
        validate_default = True,
        extra = "forbid",
        arbitrary_types_allowed = True,
        use_enum_values = True,
        strict = False,
    )

    @field_validator("*", mode="before")
    @classmethod
    def entries_take_their_keys(cls, value, info):
        """Each entry of a map keyed by `id`, which an `astra.yaml` writes without its `id` (the entry's key), with its
        key as its `id`."""
        annotation = cls.model_fields[info.field_name].annotation
        for candidate in (annotation, *getattr(annotation, "__args__", ())):
            if getattr(candidate, "__origin__", None) is not dict:
                continue
            entry_class = candidate.__args__[1]
            if not (isinstance(entry_class, type) and issubclass(entry_class, BaseModel)):
                continue
            if "id" in entry_class.model_fields and isinstance(value, dict):
                return {
                    key: {"id": key, **entry} if isinstance(entry, dict) else entry
                    for key, entry in value.items()
                }
        return value





class LinkMLMeta(RootModel):
    root: dict[str, Any] = {}
    model_config = ConfigDict(frozen=True)

    def __getattr__(self, key:str):
        return getattr(self.root, key)

    def __getitem__(self, key:str):
        return self.root[key]

    def __setitem__(self, key:str, value):
        self.root[key] = value

    def __contains__(self, key:str) -> bool:
        return key in self.root


linkml_meta = LinkMLMeta({'default_prefix': 'astra',
     'default_range': 'string',
     'description': 'The evidence certificate: what a verifier writes for an '
                    'evidence item\n'
                    'citing a `doi`, once it has checked the item against a copy '
                    'of the work,\n'
                    'saying which copy it read and what it found in it.',
     'id': 'https://w3id.org/astra/certificate',
     'imports': ['linkml:types', 'types', 'insight'],
     'license': 'https://creativecommons.org/licenses/by/4.0/',
     'name': 'certificate',
     'prefixes': {'astra': {'prefix_prefix': 'astra',
                            'prefix_reference': 'https://w3id.org/astra/'},
                  'linkml': {'prefix_prefix': 'linkml',
                             'prefix_reference': 'https://w3id.org/linkml/'}},
     'source_file': 'certificate.yaml'} )


class TextQuoteSelector(ConfiguredBaseModel):
    """
    W3C TextQuoteSelector for locating text in a document. The authoritative anchor for verification.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'class_uri': 'oa:TextQuoteSelector',
         'from_schema': 'https://w3id.org/astra/insight'})

    exact: str = Field(default=..., description="""The passage, exactly as the cited work or output writes it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TextQuoteSelector'], 'slot_uri': 'oa:exact'} })
    prefix: Optional[str] = Field(default=None, description="""The text right before `exact`, as the cited work or output writes it, spaces included, joined to `exact` with nothing between: it tells apart a passage written more than once.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TextQuoteSelector'], 'slot_uri': 'oa:prefix'} })
    suffix: Optional[str] = Field(default=None, description="""The text right after `exact`, as the cited work or output writes it, spaces included, joined to `exact` with nothing between: it tells apart a passage written more than once.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TextQuoteSelector'], 'slot_uri': 'oa:suffix'} })


class FragmentSelector(ConfiguredBaseModel):
    """
    A place in the cited work or output, given as a fragment identifier in the syntax `conforms_to` names, such as `row=5-7` in a CSV (RFC 7111). Without `conforms_to`, or with `http://tools.ietf.org/rfc/rfc8118` or W3C Web Annotation's `http://tools.ietf.org/rfc/rfc3778`, it is a PDF fragment identifier (RFC 8118 §3), such as `page=6`, with pages counted from 1.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'class_uri': 'oa:FragmentSelector',
         'from_schema': 'https://w3id.org/astra/insight'})

    value: str = Field(default=..., description="""The fragment identifier, without the leading `#`, such as `page=6`. It is non-empty, holds no ASCII space or control character and none of `\"`, `#`, `<`, `>`, `[`, the backslash, `]`, `^`, the backtick, `{`, `|` and `}`, and has `%` only before two hex digits.""", json_schema_extra = { "linkml_meta": {'annotations': {'rule': {'tag': 'rule', 'value': 'INVALID_VALUE'}},
         'domain_of': ['FragmentSelector'],
         'slot_uri': 'rdf:value'} })
    conforms_to: Optional[str] = Field(default=None, description="""The IRI of the specification of the fragment syntax `value` follows, as W3C Web Annotation gives it, such as `http://tools.ietf.org/rfc/rfc7111` for a CSV. Without it, `value` is a PDF fragment identifier (RFC 8118), as it is with `http://tools.ietf.org/rfc/rfc8118` or `http://tools.ietf.org/rfc/rfc3778`, W3C Web Annotation's IRI for PDF.""", json_schema_extra = { "linkml_meta": {'domain_of': ['FragmentSelector'], 'slot_uri': 'dcterms:conformsTo'} })

    @field_validator('value')
    def pattern_value(cls, v):
        pattern=re.compile(r"^([^\x00-\x20\x7f\x22#%<>\[\\\]^`{|}]|%[0-9A-Fa-f]{2})+$")
        if isinstance(v, list):
            for element in v:
                if isinstance(element, str) and not pattern.search(element):
                    err_msg = f"Invalid value format: {element}"
                    raise ValueError(err_msg)
        elif isinstance(v, str) and not pattern.search(v):
            err_msg = f"Invalid value format: {v}"
            raise ValueError(err_msg)
        return v


class Evidence(ConfiguredBaseModel):
    """
    What a claim rests on: a published work, cited by its `doi`, or an output, cited as an `artifact`. It has exactly one of the two, and a `version` only with a `doi`.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'exactly_one_of': [{'annotations': {'rule': {'tag': 'rule',
                                                      'value': 'INVALID_EVIDENCE_SOURCE'}},
                             'slot_conditions': {'doi': {'name': 'doi',
                                                         'required': True}}},
                            {'annotations': {'rule': {'tag': 'rule',
                                                      'value': 'INVALID_EVIDENCE_SOURCE'}},
                             'slot_conditions': {'artifact': {'name': 'artifact',
                                                              'required': True}}}],
         'from_schema': 'https://w3id.org/astra/insight',
         'rules': [{'annotations': {'rule': {'tag': 'rule',
                                             'value': 'INVALID_EVIDENCE_SOURCE'}},
                    'description': 'Evidence without a `doi` has no `version`.',
                    'postconditions': {'slot_conditions': {'version': {'name': 'version',
                                                                       'value_presence': 'ABSENT'}}},
                    'preconditions': {'slot_conditions': {'doi': {'name': 'doi',
                                                                  'value_presence': 'ABSENT'}}}}]})

    doi: Optional[str] = Field(default=None, description="""The DOI name of the cited work, such as `10.5555/12345678`.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Evidence', 'CertifiedEvidence']} })
    artifact: Optional[str] = Field(default=None, description="""A reference to the cited output, written as in an output's `inputs`. It may pin the output to a universe, the one the claim is about, such as `output1#u1`. A switch is cited as the case it takes, and each of its cases names an output other than a switch, or a switch like it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Evidence']} })
    version: Optional[int] = Field(default=None, description="""The version of the cited work, counted from 1, such as `2` for the second version of an arXiv paper.""", ge=1, json_schema_extra = { "linkml_meta": {'domain_of': ['Evidence', 'CertifiedEvidence', 'Verifier']} })
    quote: Optional[TextQuoteSelector] = Field(default=None, description="""The passage of the cited work or output the claim rests on. With a `location`, the passage is within that place; in a work cited by `doi`, it is sought within the page the `location` gives, if it gives one, else in the whole work.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Evidence', 'CertifiedEvidence']} })
    location: Optional[FragmentSelector] = Field(default=None, description="""The place in the cited work or output the claim rests on, such as `page=6`.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Evidence', 'CertifiedEvidence']} })


class Insight(ConfiguredBaseModel):
    """
    A unit of scientific knowledge backed by evidence. Used for both prior_insights (informing decisions) and findings (conclusions from the analysis).
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/astra/insight'})

    id: str = Field(default=..., description="""The insight's id, written as its key in `prior_insights` or `findings`.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Insight', 'Verifier']} })
    label: Optional[str] = Field(default=None, description="""Short human-readable name for compact rendering (margin glyphs, breadcrumbs, card titles). Optional; tooling falls back to id when absent.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Insight']} })
    claim: str = Field(default=..., description="""What the insight asserts.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Insight']} })
    description: Optional[str] = Field(default=None, description="""The reasoning behind the claim, in free prose.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Insight']} })
    evidence: list[Evidence] = Field(default=..., description="""What the claim rests on, as a list. There is at least one.""", min_length=1, json_schema_extra = { "linkml_meta": {'domain_of': ['Insight', 'EvidenceCertificate']} })
    scope: Optional[str] = Field(default=None, description="""Applicability conditions""", json_schema_extra = { "linkml_meta": {'domain_of': ['Insight']} })
    tags: Optional[list[str]] = Field(default=None, description="""Categorization tags""", min_length=1, json_schema_extra = { "linkml_meta": {'domain_of': ['Insight']} })


class EvidenceCertificate(ConfiguredBaseModel):
    """
    The certificate of one evidence item citing a `doi`, which the verifier that checked it writes as JSON: the item, the copy of the work it read, and what it found there. It holds no text of the work but the item's own quote.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/astra/certificate',
         'rules': [{'annotations': {'rule': {'tag': 'rule', 'value': 'INVALID_PAGES'}},
                    'description': "A certificate without a `media_type`, a PDF's, has "
                                   '`pages`.',
                    'postconditions': {'slot_conditions': {'pages': {'name': 'pages',
                                                                     'value_presence': 'PRESENT'}}},
                    'preconditions': {'slot_conditions': {'media_type': {'name': 'media_type',
                                                                         'value_presence': 'ABSENT'}}}},
                   {'annotations': {'rule': {'tag': 'rule', 'value': 'INVALID_PAGES'}},
                    'description': 'A certificate with a `media_type` has no `pages`.',
                    'postconditions': {'slot_conditions': {'pages': {'name': 'pages',
                                                                     'value_presence': 'ABSENT'}}},
                    'preconditions': {'slot_conditions': {'media_type': {'name': 'media_type',
                                                                         'value_presence': 'PRESENT'}}}},
                   {'annotations': {'rule': {'tag': 'rule', 'value': 'INVALID_PAGES'}},
                    'description': 'A certificate with a `media_type` has no `page`.',
                    'postconditions': {'slot_conditions': {'page': {'name': 'page',
                                                                    'value_presence': 'ABSENT'}}},
                    'preconditions': {'slot_conditions': {'media_type': {'name': 'media_type',
                                                                         'value_presence': 'PRESENT'}}}},
                   {'annotations': {'rule': {'tag': 'rule', 'value': 'INVALID_PAGES'}},
                    'description': 'A certificate without a `media_type` whose '
                                   'evidence has a `quote` has a `page`.',
                    'postconditions': {'slot_conditions': {'page': {'name': 'page',
                                                                    'value_presence': 'PRESENT'}}},
                    'preconditions': {'slot_conditions': {'evidence': {'name': 'evidence',
                                                                       'range_expression': {'slot_conditions': {'quote': {'name': 'quote',
                                                                                                                          'value_presence': 'PRESENT'}}}},
                                                          'media_type': {'name': 'media_type',
                                                                         'value_presence': 'ABSENT'}}}},
                   {'annotations': {'rule': {'tag': 'rule', 'value': 'INVALID_PAGES'}},
                    'description': 'A certificate whose evidence has no `quote` has no '
                                   '`page`.',
                    'postconditions': {'slot_conditions': {'page': {'name': 'page',
                                                                    'value_presence': 'ABSENT'}}},
                    'preconditions': {'slot_conditions': {'evidence': {'name': 'evidence',
                                                                       'range_expression': {'slot_conditions': {'quote': {'name': 'quote',
                                                                                                                          'value_presence': 'ABSENT'}}}}}}}],
         'tree_root': True})

    spec_version: str = Field(default=..., description="""The version of the ASTRA specification the certificate follows, such as `0.1.0`, which fixes how the quote and the text of the work were normalised.""", json_schema_extra = { "linkml_meta": {'domain_of': ['EvidenceCertificate']} })
    evidence: CertifiedEvidence = Field(default=..., description="""The evidence item, as `astra.yaml` gives it. Its canonical JSON hashes to the name of the certificate's file.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Insight', 'EvidenceCertificate']} })
    media_type: Optional[str] = Field(default=None, description="""The media type of the copy the verifier read, such as `text/html`, where it isn't a PDF. Without it, the copy is a PDF.""", json_schema_extra = { "linkml_meta": {'domain_of': ['EvidenceCertificate']} })
    content_hash: str = Field(default=..., description="""The SHA-256 digest of the copy of the work the verifier read, one file, never of something standing in for it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['EvidenceCertificate']} })
    size: int = Field(default=..., description="""The size in bytes of the copy the verifier read, never of something standing in for it.""", ge=0, json_schema_extra = { "linkml_meta": {'domain_of': ['EvidenceCertificate']} })
    pages: Optional[int] = Field(default=None, description="""The number of pages of the copy the verifier read, a PDF. A certificate has it exactly when it has no `media_type`.""", ge=1, json_schema_extra = { "linkml_meta": {'domain_of': ['EvidenceCertificate']} })
    page: Optional[int] = Field(default=None, description="""The page the evidence's `quote` was found on, counted from 1: the one the evidence's `location` gives, if it gives one, else the page that holds the first character of the quote's first occurrence. A certificate has it exactly when it has no `media_type` and its evidence has a `quote`.""", ge=1, json_schema_extra = { "linkml_meta": {'domain_of': ['EvidenceCertificate']} })
    verifier: Verifier = Field(default=..., description="""The verifier that checked the evidence and wrote the certificate.""", json_schema_extra = { "linkml_meta": {'domain_of': ['EvidenceCertificate']} })
    verified: str = Field(default=..., description="""When the verifier checked the evidence, in UTC to the millisecond, such as `2026-11-16T10:00:00.000Z`.""", json_schema_extra = { "linkml_meta": {'domain_of': ['EvidenceCertificate']} })


class CertifiedEvidence(ConfiguredBaseModel):
    """
    The evidence item a certificate is of: evidence citing a `doi`, exactly as `astra.yaml` gives it.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/astra/certificate'})

    doi: str = Field(default=..., description="""The DOI name of the cited work, such as `10.5555/12345678`.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Evidence', 'CertifiedEvidence']} })
    version: Optional[int] = Field(default=None, description="""The version of the cited work, counted from 1, such as `2` for the second version of an arXiv paper.""", ge=1, json_schema_extra = { "linkml_meta": {'domain_of': ['Evidence', 'CertifiedEvidence', 'Verifier']} })
    quote: Optional[TextQuoteSelector] = Field(default=None, description="""The passage of the cited work the claim rests on, sought within the page the evidence's `location` gives, if it gives one, else in the whole work.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Evidence', 'CertifiedEvidence']} })
    location: Optional[FragmentSelector] = Field(default=None, description="""The place in the cited work the claim rests on, such as `page=6`.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Evidence', 'CertifiedEvidence']} })


class Verifier(ConfiguredBaseModel):
    """
    The software that checked the evidence against a copy of the work and wrote the certificate.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/astra/certificate'})

    id: str = Field(default=..., description="""The verifier's name, such as `astra-tools`.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Insight', 'Verifier']} })
    version: str = Field(default=..., description="""The verifier's version, such as `0.3.0`.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Evidence', 'CertifiedEvidence', 'Verifier']} })


# Model rebuild
# see https://pydantic-docs.helpmanual.io/usage/models/#rebuilding-a-model
TextQuoteSelector.model_rebuild()
FragmentSelector.model_rebuild()
Evidence.model_rebuild()
Insight.model_rebuild()
EvidenceCertificate.model_rebuild()
CertifiedEvidence.model_rebuild()
Verifier.model_rebuild()
