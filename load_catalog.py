import json
from datahub.emitter.mce_builder import make_dataset_urn, make_user_urn, make_tag_urn
from datahub.emitter.mcp import MetadataChangeProposalWrapper
from datahub.emitter.rest_emitter import DatahubRestEmitter
from datahub.metadata.schema_classes import (
    DatasetPropertiesClass, OwnershipClass, OwnerClass, OwnershipTypeClass,
    GlobalTagsClass, TagAssociationClass, SchemaMetadataClass, SchemaFieldClass,
    SchemaFieldDataTypeClass, NumberTypeClass, StringTypeClass, OtherSchemaClass)

emitter = DatahubRestEmitter("http://localhost:8080")
catalog = json.load(open("catalog.json", encoding="utf-8"))

for d in catalog:
    urn = make_dataset_urn(platform="kaggle", name=d["name"], env="PROD")
    props = {k: str(v) for k, v in d.items()
             if k not in ("name", "title", "description", "columns", "tags", "url")}
    props["tags"] = ", ".join(d["tags"])
    aspects = [
        DatasetPropertiesClass(name=d["title"], description=d["description"],
                               externalUrl=d["url"], customProperties=props),
        OwnershipClass(owners=[OwnerClass(owner=make_user_urn(d["owner"].replace(" ", "_")),
                                          type=OwnershipTypeClass.TECHNICAL_OWNER)]),
        GlobalTagsClass(tags=[TagAssociationClass(tag=make_tag_urn(t.replace(" ", "_")))
                              for t in d["tags"]]),
        SchemaMetadataClass(
            schemaName=d["name"], platform="urn:li:dataPlatform:kaggle", version=0, hash="",
            platformSchema=OtherSchemaClass(rawSchema=""),
            fields=[SchemaFieldClass(
                fieldPath=c["name"], nativeDataType=c["type"],
                type=SchemaFieldDataTypeClass(
                    type=StringTypeClass() if c["type"] == "string" else NumberTypeClass()),
                description=c.get("description")) for c in d["columns"]]),
    ]
    for a in aspects:
        emitter.emit(MetadataChangeProposalWrapper(entityUrn=urn, aspect=a))
    print("loaded", d["name"])