"""Expose the repository's extractor and report models to an external caller."""
import extract
import preview
import projection_scope
import summary
import viewer


def definitions(rows):
    # parse_definitions returns lists of (path, definition) pairs.
    return {k: list(map(tuple, entries)) for k, entries in rows.items()}


def model(data):
    return viewer.expected(data["merge"], data["head"], definitions(data["left"]),
                           definitions(data["right"]), data["groups"])


def call(operation, data, root):
    if operation == "extract":
        return extract.extract(data)
    if operation == "scope":
        return projection_scope.reviewed_scope(data["rows"], sound_present=data["present"])
    if operation == "policy":
        return dict(pending=projection_scope.PENDING, sound=projection_scope.SOUND_OWNER,
                    owners=sorted(viewer.OWNERS), families=sorted(preview.FAMILIES))
    if operation == "validate":
        return preview.validate(data)
    if operation == "summary":
        return summary.summarize(data)
    if operation == "model":
        return model(data)
    raise KeyError(operation)
