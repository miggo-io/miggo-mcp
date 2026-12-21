"""Static MCP tool definitions for Miggo's public API surface."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Mapping, Sequence
from typing import Annotated, Any, get_args

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import BeforeValidator, Field, WithJsonSchema

from ..client import MiggoPublicClient
from ..config import PublicServerSettings
from ..constants import (
    ACCESS_KEY_DEFAULT_SORT,
    API_MAX_PAGE_SIZE,
    CLOUD_RESOURCE_DEFAULT_SORT,
    DATA_SOURCE_DEFAULT_SORT,
    DATA_SOURCE_TABLE_DEFAULT_SORT,
    DEPENDENCY_DEFAULT_SORT,
    DOMAIN_DEFAULT_SORT,
    DOWNSTREAM_KINDS,
    ENDPOINT_DEFAULT_SORT,
    FINDING_DEFAULT_SORT,
    INTEGRATION_DEFAULT_SORT,
    MAX_PAGE_SIZE,
    SENSOR_DEFAULT_SORT,
    SENSOR_NODE_DEFAULT_SORT,
    THIRD_PARTY_DEFAULT_SORT,
    VULNERABILITY_DEFAULT_SORT,
    WAF_RULE_DEFAULT_SORT,
    AccessKeyField,
    AccessKeySortField,
    AccessKeyStatus,
    CloudResourceField,
    CloudResourceSortField,
    DataSourceField,
    DataSourceSortField,
    DataSourceTableSortField,
    DependencyField,
    DomainEdgeProtection,
    DomainField,
    DomainSortField,
    DownstreamKind,
    DownstreamSortField,
    EndpointField,
    EndpointSortField,
    FindingField,
    FindingSeverity,
    FindingStatus,
    FindingType,
    IntegrationField,
    IntegrationSortField,
    IntegrationStatus,
    SensorField,
    SensorNodeField,
    SensorNodeSortField,
    SensorSortField,
    SensorStatus,
    ServiceField,
    ServiceSortField,
    SortDirection,
    ThirdPartyField,
    ThirdPartySortField,
    VulnerabilityDependencyStatus,
    VulnerabilityField,
    VulnerabilitySeverity,
    VulnerabilityStatus,
    WafRuleField,
    WafRuleSortField,
)
from ..query import compose_params
from ..response import collection_response, scalar_response, single_response

ToolCallable = Callable[..., Awaitable[dict[str, object]]]

_READ_ONLY_ANNOTATIONS = ToolAnnotations(
    readOnlyHint=True,
    destructiveHint=False,
    idempotentHint=True,
    openWorldHint=True,
)


def _parse_skip(value: int | float | None) -> int | None:
    """Parse and validate skip parameter, converting from float if needed."""
    if value is None:
        return None
    # Pydantic may coerce int to float; convert back
    int_value = int(value)
    if value != int_value:
        raise ValueError(f"skip must be an integer, got {value}")
    if int_value < 0:
        raise ValueError(f"skip must be non-negative, got {int_value}")
    return int_value


def _parse_take(value: int | float | None) -> int | None:
    """Parse and validate take parameter, converting from float if needed."""
    if value is None:
        return None
    # Pydantic may coerce int to float; convert back
    int_value = int(value)
    if value != int_value:
        raise ValueError(f"take must be an integer, got {value}")
    if int_value < 0:
        raise ValueError(f"take must be non-negative, got {int_value}")
    if int_value > MAX_PAGE_SIZE:
        raise ValueError(f"take must be <= {MAX_PAGE_SIZE}, got {int_value}")
    return int_value


# Type aliases for paging parameters with validation
# TODO: Claude with cursor *sometimes* has problem with these tool calls,
# passing in a string which fails conversion. It's oddly difficult to debug what
# calls are happening in practice
Skip = Annotated[
    int | None,
    BeforeValidator(_parse_skip),
    WithJsonSchema({"type": "integer", "nullable": True}),
]
Take = Annotated[
    int | None,
    BeforeValidator(_parse_take),
    WithJsonSchema({"type": "integer", "nullable": True}),
]


def register_all_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register the complete set of Miggo public MCP tools."""
    tools: dict[str, Callable[..., Awaitable[dict[str, object]]]] = {}
    tools.update(register_services_tools(server, settings, client))
    tools.update(register_endpoints_tools(server, settings, client))
    tools.update(register_third_parties_tools(server, settings, client))
    tools.update(register_findings_tools(server, settings, client))
    tools.update(register_vulnerabilities_tools(server, settings, client))
    tools.update(register_dependencies_tools(server, settings, client))
    tools.update(register_downstream_tools(server, settings, client))
    tools.update(register_data_sources_tools(server, settings, client))
    tools.update(register_domains_tools(server, settings, client))
    tools.update(register_cloud_resources_tools(server, settings, client))
    tools.update(register_project_tools(server, settings, client))
    tools.update(register_connectors_tools(server, settings, client))
    tools.update(register_notification_channels_tools(server, settings, client))
    tools.update(register_ticketing_integrations_tools(server, settings, client))
    tools.update(register_sensors_tools(server, settings, client))
    tools.update(register_sensor_nodes_tools(server, settings, client))
    tools.update(register_access_keys_tools(server, settings, client))
    tools.update(register_waf_rules_tools(server, settings, client))
    return tools


def register_services_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for Miggo services endpoints."""
    default_sort = _parse_default_sort(settings.default_sort)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def services_search(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        is_internet_facing: bool | None = None,
        is_third_party_communication: bool | None = None,
        is_authenticated: bool | None = None,
        is_ai_related: bool | None = None,
        technologies: Sequence[str] | None = None,
        risks: Sequence[str] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[ServiceSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search for services in your Miggo environment. Use to get an
        overview of what's running and get a feel for what's available.

        Data fields:
        - id: service ID
        - name: service name (nullable)
        - isInternetFacing: internet-exposed flag (nullable)
        - isAuthenticated: requires auth flag (nullable)
        - type: resource type ("service")
        - isThirdPartyCommunication: connects to third parties
        - isAiRelated: observed being used by an AI workload (nullable)
        - dataSensitivity: sensitivity tags (PII | PCI | PHI | SECRET | TOKEN)
        - createdAt: created timestamp
        - updatedAt: updated timestamp
        - technology: primary technology/language (nullable)
        - lastAccessed: last access timestamp (nullable)
        - sources: source systems
        - domains: associated domains
        - risk: risk score or label (string | number | null)
        - evidence: inventory evidence keyed by tag (deprecated in lists)
        - evidenceAvailability: sparse map of api_auth_status, internet_facing,
          is_ai_related to true when evidence exists; empty {} when none exists.
          Use services_get to retrieve full evidence for one record.
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            isInternetFacing=is_internet_facing,
            isThirdPartyCommunication=is_third_party_communication,
            isAuthenticated=is_authenticated,
            isAiRelated=is_ai_related,
            technology=technologies,
            risk=risks,
        )

        sort_params = _resolve_sort(sort, default_sort)
        payload = await _fetch_collection_pages(
            client,
            "/v1/services/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=sort_params,
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def services_get(
        service_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single service by id.

        Includes full evidence and evidenceAvailability. Unknown or hidden IDs
        raise an error (the API answers 404).

        Returns:
        - data: Service object (see fields listed in services_search)
        - meta: optional metadata if present in API response
        - status: optional HTTP status code from Miggo
        """
        payload = await client.get("/v1/services/single", params={"id": service_id})
        return single_response(payload, resource_label="service", record_id=service_id)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def services_count(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        is_internet_facing: bool | None = None,
        is_third_party_communication: bool | None = None,
        is_authenticated: bool | None = None,
        is_ai_related: bool | None = None,
        technologies: Sequence[str] | None = None,
        risks: Sequence[str] | None = None,
    ) -> dict[str, object]:
        """Count services matching filters.

        Purpose: Quickly assess result size or drive pagination UI without fetching records.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            name=names,
            isInternetFacing=is_internet_facing,
            isThirdPartyCommunication=is_third_party_communication,
            isAuthenticated=is_authenticated,
            isAiRelated=is_ai_related,
            technology=technologies,
            risk=risks,
        )

        params = compose_params(filters=filters)

        payload = await client.get("/v1/services/count", params=params)

        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def services_facets(
        *,
        fields: Sequence[ServiceField] | None = None,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        is_internet_facing: bool | None = None,
        is_third_party_communication: bool | None = None,
        is_authenticated: bool | None = None,
        is_ai_related: bool | None = None,
        technologies: Sequence[str] | None = None,
        risks: Sequence[str] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[ServiceSortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for service objects.

        Returns:
        - data: object mapping fieldName -> list of string values
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            isInternetFacing=is_internet_facing,
            isThirdPartyCommunication=is_third_party_communication,
            isAuthenticated=is_authenticated,
            isAiRelated=is_ai_related,
            technology=technologies,
            risk=risks,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, default_sort),
            search=search,
        )

        payload = await client.get("/v1/services/facets", params=params)
        return collection_response(payload)

    return {
        "services_search": services_search,
        "services_get": services_get,
        "services_count": services_count,
        "services_facets": services_facets,
    }


def register_endpoints_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for Miggo endpoint resources."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def endpoints_search(
        *,
        ids: Sequence[str] | None = None,
        actions: Sequence[str] | None = None,
        routes: Sequence[str] | None = None,
        service_ids: Sequence[str] | None = None,
        data_sensitivities: Sequence[str] | None = None,
        is_internet_facing: bool | None = None,
        is_authenticated: bool | None = None,
        is_third_party_communication: bool | None = None,
        is_ai_related: bool | None = None,
        risk_scores: Sequence[float] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[EndpointSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search for endpoints in your Miggo environment. Use when more
        in-depth understanding of the environment is needed, or when looking
        for specific endpoints or how services are connected.

        Data fields:
        - id: endpoint ID
        - type: resource type ("endpoint")
        - apiType: API style (nullable)
        - action: HTTP method/action (nullable)
        - route: path/route pattern (nullable)
        - risk: risk score (number | null)
        - serviceId: parent service ID (nullable)
        - dataSensitivity: sensitivity tags (PII | PCI | PHI | SECRET | TOKEN)
        - domains: associated domains
        - isInternetFacing: internet-exposed flag
        - isAuthenticated: requires auth flag
        - isThirdPartyCommunication: connects to third parties
        - isAiRelated: observed being used by an AI workload (nullable)
        - evidence: inventory evidence keyed by tag (deprecated in lists)
        - evidenceAvailability: sparse map of api_auth_status, internet_facing,
          is_ai_related to true when evidence exists; empty {} when none exists.
          Use endpoints_get to retrieve full evidence for one record.
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            action=actions,
            route=routes,
            serviceId=service_ids,
            dataSensitivity=data_sensitivities,
            isInternetFacing=is_internet_facing,
            isAuthenticated=is_authenticated,
            isThirdPartyCommunication=is_third_party_communication,
            isAiRelated=is_ai_related,
            risk=risk_scores,
        )

        sort_params = _resolve_sort(sort, ENDPOINT_DEFAULT_SORT)
        payload = await _fetch_collection_pages(
            client,
            "/v1/endpoints/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=sort_params,
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def endpoints_get(
        endpoint_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single endpoint by id.

        Includes full evidence and evidenceAvailability. Unknown or hidden IDs
        raise an error (the API answers 404).

        Returns:
        - data: Endpoint object (see fields listed in endpoints_search)
        """
        payload = await client.get("/v1/endpoints/single", params={"id": endpoint_id})
        return single_response(
            payload, resource_label="endpoint", record_id=endpoint_id
        )

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def endpoints_count(
        *,
        ids: Sequence[str] | None = None,
        actions: Sequence[str] | None = None,
        routes: Sequence[str] | None = None,
        service_ids: Sequence[str] | None = None,
        data_sensitivities: Sequence[str] | None = None,
        is_internet_facing: bool | None = None,
        is_authenticated: bool | None = None,
        is_third_party_communication: bool | None = None,
        is_ai_related: bool | None = None,
        risk_scores: Sequence[float] | None = None,
    ) -> dict[str, object]:
        """Count the number of endpoints matching the given filters.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            action=actions,
            route=routes,
            serviceId=service_ids,
            dataSensitivity=data_sensitivities,
            isInternetFacing=is_internet_facing,
            isAuthenticated=is_authenticated,
            isThirdPartyCommunication=is_third_party_communication,
            isAiRelated=is_ai_related,
            risk=risk_scores,
        )

        params = compose_params(filters=filters)
        payload = await client.get("/v1/endpoints/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def endpoints_facets(
        *,
        fields: Sequence[EndpointField] | None = None,
        ids: Sequence[str] | None = None,
        actions: Sequence[str] | None = None,
        routes: Sequence[str] | None = None,
        service_ids: Sequence[str] | None = None,
        data_sensitivities: Sequence[str] | None = None,
        is_internet_facing: bool | None = None,
        is_authenticated: bool | None = None,
        is_third_party_communication: bool | None = None,
        is_ai_related: bool | None = None,
        risk_scores: Sequence[float] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[EndpointSortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for endpoint objects.

        Returns:
        - data: object mapping fieldName -> list of string values
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            action=actions,
            route=routes,
            serviceId=service_ids,
            dataSensitivity=data_sensitivities,
            isInternetFacing=is_internet_facing,
            isAuthenticated=is_authenticated,
            isThirdPartyCommunication=is_third_party_communication,
            isAiRelated=is_ai_related,
            risk=risk_scores,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, ENDPOINT_DEFAULT_SORT),
            search=search,
        )

        payload = await client.get("/v1/endpoints/facets", params=params)
        return collection_response(payload)

    return {
        "endpoints_search": endpoints_search,
        "endpoints_get": endpoints_get,
        "endpoints_count": endpoints_count,
        "endpoints_facets": endpoints_facets,
    }


def register_third_parties_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for third-party relationship endpoints."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def third_parties_search(
        *,
        ids: Sequence[str] | None = None,
        domains: Sequence[str] | None = None,
        service_names: Sequence[str] | None = None,
        is_ai_related: bool | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[ThirdPartySortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search for third-parties in your Miggo environment. These are
        services external to the environment, like SaaS vendors. Use when
        there's a need to assess third-party risk, data exposure, or compliance

        Data fields:
        - id: third-party ID
        - type: resource type ("third-party")
        - domain: third-party domain
        - service: which service calls this third party
        - isAiRelated: observed being used by an AI workload (nullable)
        - evidence: inventory evidence keyed by tag (deprecated in lists)
        - evidenceAvailability: sparse map of api_auth_status, internet_facing,
          is_ai_related to true when evidence exists; empty {} when none exists.
          Use third_parties_get to retrieve full evidence for one record.
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            domain=domains,
            service=service_names,
            isAiRelated=is_ai_related,
        )

        sort_params = _resolve_sort(sort, THIRD_PARTY_DEFAULT_SORT)
        payload = await _fetch_collection_pages(
            client,
            "/v1/third-parties/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=sort_params,
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def third_parties_get(
        third_party_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single third-party by id.

        Includes full evidence and evidenceAvailability. Unknown or hidden IDs
        raise an error (the API answers 404).

        Returns:
        - data: ThirdParty object (see fields listed in third_parties_search)
        """
        payload = await client.get(
            "/v1/third-parties/single", params={"id": third_party_id}
        )
        return single_response(
            payload, resource_label="third-party", record_id=third_party_id
        )

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def third_parties_count(
        *,
        ids: Sequence[str] | None = None,
        domains: Sequence[str] | None = None,
        service_names: Sequence[str] | None = None,
        is_ai_related: bool | None = None,
    ) -> dict[str, object]:
        """Count the number of third-parties matching the given filters.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            domain=domains,
            service=service_names,
            isAiRelated=is_ai_related,
        )

        params = compose_params(filters=filters)
        payload = await client.get("/v1/third-parties/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def third_parties_facets(
        *,
        fields: Sequence[ThirdPartyField] | None = None,
        ids: Sequence[str] | None = None,
        domains: Sequence[str] | None = None,
        service_names: Sequence[str] | None = None,
        is_ai_related: bool | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[ThirdPartySortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for third-party objects.

        Returns:
        - data: object mapping fieldName -> list of string values
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            domain=domains,
            service=service_names,
            isAiRelated=is_ai_related,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, THIRD_PARTY_DEFAULT_SORT),
            search=search,
        )
        payload = await client.get("/v1/third-parties/facets", params=params)
        return collection_response(payload)

    return {
        "third_parties_search": third_parties_search,
        "third_parties_get": third_parties_get,
        "third_parties_count": third_parties_count,
        "third_parties_facets": third_parties_facets,
    }


def register_findings_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for findings endpoints."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def findings_search(
        *,
        ids: Sequence[str] | None = None,
        types: Sequence[FindingType] | None = None,
        severities: Sequence[FindingSeverity] | None = None,
        statuses: Sequence[FindingStatus] | None = None,
        descriptions: Sequence[str] | None = None,
        rule_ids: Sequence[str] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[FindingField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search security findings.

        Purpose: Search posture/drift/incidents with filters/sort/paging.

        Data fields:
        - id: finding ID
        - type: category (THREAT_DETECTION | POSTURE | DRIFT | INCIDENT)
        - findingSubType: subtype label (nullable)
        - severity: severity level
        - status: lifecycle status
        - name: finding title
        - description: finding details
        - ruleId: rule identifier
        - entities: related entities (endpoint/external-service/service/third-party/data-source/dns-record/cloud-resource/domain/vulnerability/cve_name)
        - detectedAt: detection timestamp
        - remediation: remediation guidance (nullable)
        - createdAt: created timestamp
        - updatedAt: updated timestamp
        - evidence: evidence stubs, type only (configuration/custom/span/trace/
          stack-trace/markdown/process_tree). Call ``findings_get`` for the payloads.
        - values: additional key-value data
        - attackStep: attack step (access/penetration/exploitation/impact/null)
        - mitigation: mitigation guidance (nullable)
        - tenantId: tenant identifier
        - projectId: project identifier
        - ticketId: external ticket id (nullable)
        - sensitiveData: sensitivity tags (PII | PCI | PHI | SECRET | TOKEN) (nullable)
        - ruleName: rule name (nullable)
        - policyName: policy name (nullable)
        - ticket: linked ticket object (nullable)
        - isInternetFacing: internet-exposed flag (nullable)
        - isWafProtected: WAF protection flag (nullable)
        - is3rdPartyAccess: third-party access flag (nullable)
        - isEncrypted: encryption flag (nullable)
        - isAuthorized: authorization enforced flag (nullable)
        - isAuthenticated: authentication enforced flag (nullable)
        - summary: short summary (nullable)
        - story: attack story steps (nullable)
        - account: cloud account (nullable)
        - region: cloud region (nullable)
        - cluster: cluster name (nullable)
        - namespace: namespace (nullable)
        - deployment: deployment name (nullable)
        - pod: pod name (nullable)
        - container: container name (nullable)
        - entityType: primary entity type (nullable)
        - indicator: indicator list (e.g., isInternetFacing) (nullable)
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            type=types,
            severity=severities,
            status=statuses,
            description=descriptions,
            ruleId=rule_ids,
        )

        sort_params = _resolve_sort(sort, FINDING_DEFAULT_SORT)
        payload = await _fetch_collection_pages(
            client,
            "/v1/findings/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=sort_params,
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def findings_get(
        finding_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single finding by id.

        Purpose: Retrieve a Finding record for details or joins.

        Returns:
        - data: Finding object (see fields listed in findings_search)
        - meta: optional metadata if present in API response
        - status: optional HTTP status code from Miggo
        """
        payload = await client.get("/v1/findings/single", params={"id": finding_id})
        return single_response(payload, resource_label="finding", record_id=finding_id)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def findings_count(
        *,
        ids: Sequence[str] | None = None,
        types: Sequence[FindingType] | None = None,
        severities: Sequence[FindingSeverity] | None = None,
        statuses: Sequence[FindingStatus] | None = None,
        descriptions: Sequence[str] | None = None,
        rule_ids: Sequence[str] | None = None,
    ) -> dict[str, object]:
        """Count findings matching filters.

        Purpose: Determine result size or drive pagination without fetching records.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            type=types,
            severity=severities,
            status=statuses,
            description=descriptions,
            ruleId=rule_ids,
        )

        params = compose_params(filters=filters)
        payload = await client.get("/v1/findings/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def findings_facets(
        *,
        fields: Sequence[FindingField] | None = None,
        ids: Sequence[str] | None = None,
        types: Sequence[FindingType] | None = None,
        severities: Sequence[FindingSeverity] | None = None,
        statuses: Sequence[FindingStatus] | None = None,
        descriptions: Sequence[str] | None = None,
        rule_ids: Sequence[str] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[FindingField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Retrieve facets for findings.

        Purpose: Get possible field values after filters to power filters/auto-complete.

        Returns:
        - data: object mapping fieldName -> list of string values
        - meta: object with query info (sort/take/skip) when provided
        - status: optional HTTP status code from Miggo
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            type=types,
            severity=severities,
            status=statuses,
            description=descriptions,
            ruleId=rule_ids,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, FINDING_DEFAULT_SORT),
            search=search,
        )
        payload = await client.get("/v1/findings/facets", params=params)
        return collection_response(payload)

    return {
        "findings_search": findings_search,
        "findings_get": findings_get,
        "findings_count": findings_count,
        "findings_facets": findings_facets,
    }


def register_vulnerabilities_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for vulnerability endpoints."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def vulnerabilities_search(
        *,
        ids: Sequence[str] | None = None,
        cvss_scores: Sequence[str] | None = None,
        dependency_statuses: Sequence[VulnerabilityDependencyStatus] | None = None,
        image_names: Sequence[str] | None = None,
        severities: Sequence[VulnerabilitySeverity] | None = None,
        service_ids: Sequence[str] | None = None,
        statuses: Sequence[VulnerabilityStatus] | None = None,
        service_names: Sequence[str] | None = None,
        service_sensitivity_tags: Sequence[str] | None = None,
        is_internet_facing: bool | None = None,
        fixed_versions: Sequence[str] | None = None,
        vulnerability_ids: Sequence[str] | None = None,
        packages: Sequence[str] | None = None,
        has_public_fix: bool | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[VulnerabilityField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search known vulnerabilities.

        Purpose: Search vulnerabilities across services/images/packages with filters/sort/paging.

        Data fields:
        - id: vulnerability record ID
        - cvss: CVSS score (nullable)
        - riskScore: Miggo risk score (nullable); sort by it to prioritise
        - cwe: CWE identifier (nullable)
        - dependencyStatus: execution status (STATIC | LOADED | EXECUTED | FUNCTION EXECUTED | null)
        - imageName: image name (nullable)
        - severity: severity level
        - serviceId: related service ID (nullable)
        - status: lifecycle status (nullable)
        - serviceName: related service name (nullable)
        - serviceSensitivitiesTags: service sensitivity tags (nullable)
        - lastSeen: last seen timestamp
        - createdAt: created timestamp
        - updatedAt: updated timestamp
        - isInternetFacing: internet-exposed flag
        - cluster: cluster name (nullable)
        - namespace: namespace (nullable)
        - type: resource type ("vulnerability")
        - vulnId: vulnerability identifier (nullable)
        - package: affected package name
        - hasPublicFix: public fix available flag
        - fixedVersions: fixed version list (nullable)
        - packagePaths: filesystem paths the vulnerable package was found at
        - evidences: runtime stack traces proving the package executed
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            cvss=cvss_scores,
            dependencyStatus=dependency_statuses,
            imageName=image_names,
            severity=severities,
            serviceId=service_ids,
            status=statuses,
            serviceName=service_names,
            serviceSensitivitiesTags=service_sensitivity_tags,
            isInternetFacing=is_internet_facing,
            fixedVersions=fixed_versions,
            vulnId=vulnerability_ids,
            package=packages,
            hasPublicFix=has_public_fix,
        )

        sort_params = _resolve_sort(sort, VULNERABILITY_DEFAULT_SORT)
        payload = await _fetch_collection_pages(
            client,
            "/v1/vulnerabilities/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=sort_params,
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def vulnerabilities_get(
        vulnerability_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single vulnerability by id.

        Purpose: Retrieve a Vulnerability record for details or joins.

        Returns:
        - data: Vulnerability object (see fields listed in vulnerabilities_search)
        - meta: optional metadata if present in API response
        - status: optional HTTP status code from Miggo
        """
        params = compose_params(
            filters={"id": [vulnerability_id]},
            take=1,
            sort=_resolve_sort(None, VULNERABILITY_DEFAULT_SORT),
        )
        payload = await client.get("/v1/vulnerabilities/", params=params)

        vulnerabilities = payload.get("data") or []
        if not vulnerabilities:
            raise ValueError(f"No vulnerability found for id {vulnerability_id!r}")

        response = {"data": vulnerabilities[0]}
        meta = payload.get("meta")
        if isinstance(meta, Mapping) and meta:
            response["meta"] = meta
        return response

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def vulnerabilities_count(
        *,
        ids: Sequence[str] | None = None,
        cvss_scores: Sequence[str] | None = None,
        dependency_statuses: Sequence[VulnerabilityDependencyStatus] | None = None,
        image_names: Sequence[str] | None = None,
        severities: Sequence[VulnerabilitySeverity] | None = None,
        service_ids: Sequence[str] | None = None,
        statuses: Sequence[VulnerabilityStatus] | None = None,
        service_names: Sequence[str] | None = None,
        service_sensitivity_tags: Sequence[str] | None = None,
        is_internet_facing: bool | None = None,
        fixed_versions: Sequence[str] | None = None,
        vulnerability_ids: Sequence[str] | None = None,
        packages: Sequence[str] | None = None,
        has_public_fix: bool | None = None,
    ) -> dict[str, object]:
        """Count vulnerabilities matching filters.

        Purpose: Determine result size or drive pagination without fetching records.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            cvss=cvss_scores,
            dependencyStatus=dependency_statuses,
            imageName=image_names,
            severity=severities,
            serviceId=service_ids,
            status=statuses,
            serviceName=service_names,
            serviceSensitivitiesTags=service_sensitivity_tags,
            isInternetFacing=is_internet_facing,
            fixedVersions=fixed_versions,
            vulnId=vulnerability_ids,
            package=packages,
            hasPublicFix=has_public_fix,
        )

        params = compose_params(filters=filters)
        payload = await client.get("/v1/vulnerabilities/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def vulnerabilities_facets(
        *,
        fields: Sequence[VulnerabilityField] | None = None,
        ids: Sequence[str] | None = None,
        cvss_scores: Sequence[str] | None = None,
        dependency_statuses: Sequence[VulnerabilityDependencyStatus] | None = None,
        image_names: Sequence[str] | None = None,
        severities: Sequence[VulnerabilitySeverity] | None = None,
        service_ids: Sequence[str] | None = None,
        statuses: Sequence[VulnerabilityStatus] | None = None,
        service_names: Sequence[str] | None = None,
        service_sensitivity_tags: Sequence[str] | None = None,
        is_internet_facing: bool | None = None,
        fixed_versions: Sequence[str] | None = None,
        vulnerability_ids: Sequence[str] | None = None,
        packages: Sequence[str] | None = None,
        has_public_fix: bool | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[VulnerabilityField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Retrieve facets for vulnerabilities.

        Purpose: Get possible field values after filters to power filters/auto-complete.

        Returns:
        - data: object mapping fieldName -> list of string values
        - meta: object with query info (sort/take/skip) when provided
        - status: optional HTTP status code from Miggo
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            cvss=cvss_scores,
            dependencyStatus=dependency_statuses,
            imageName=image_names,
            severity=severities,
            serviceId=service_ids,
            status=statuses,
            serviceName=service_names,
            serviceSensitivitiesTags=service_sensitivity_tags,
            isInternetFacing=is_internet_facing,
            fixedVersions=fixed_versions,
            vulnId=vulnerability_ids,
            package=packages,
            hasPublicFix=has_public_fix,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, VULNERABILITY_DEFAULT_SORT),
            search=search,
        )
        payload = await client.get("/v1/vulnerabilities/facets", params=params)
        return collection_response(payload)

    return {
        "vulnerabilities_search": vulnerabilities_search,
        "vulnerabilities_get": vulnerabilities_get,
        "vulnerabilities_count": vulnerabilities_count,
        "vulnerabilities_facets": vulnerabilities_facets,
    }


def register_dependencies_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for dependency endpoints."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def dependencies_search(
        *,
        names: Sequence[str] | None = None,
        versions: Sequence[str] | None = None,
        name_and_versions: Sequence[str] | None = None,
        image_names: Sequence[str] | None = None,
        latest_versions: Sequence[str] | None = None,
        service_names: Sequence[str] | None = None,
        statuses: Sequence[str] | None = None,
        languages: Sequence[str] | None = None,
        last_seen: Sequence[float] | None = None,
        is_service_internet_facing: bool | None = None,
        vulnerability_ids: Sequence[str] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[DependencyField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search software dependencies across services and images.

        Data fields:
        - id: dependency ID
        - type: resource type ("dependency")
        - name: dependency package name
        - version: currently detected version
        - nameAndVersion: combined identifier (e.g., package@version)
        - imageName: associated container image (nullable)
        - latestVersion: Miggo's latest known version
        - serviceName: service using the dependency
        - status: lifecycle status string (e.g., up_to_date)
        - language: ecosystem/language identifier
        - lastSeen: last observed timestamp (epoch milliseconds)
        - firstSeen: first observed timestamp (epoch milliseconds)
        - createdAt / updatedAt: record timestamps
        - isServiceInternetFacing: whether the owning service is internet-exposed
        - vulnerabilities: related vulnerability summaries
        """

        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            name=names,
            version=versions,
            nameAndVersion=name_and_versions,
            imageName=image_names,
            latestVersion=latest_versions,
            serviceName=service_names,
            status=statuses,
            language=languages,
            lastSeen=last_seen,
            isServiceInternetFacing=is_service_internet_facing,
            vulnerabilities=vulnerability_ids,
        )

        sort_params = _resolve_sort(sort, DEPENDENCY_DEFAULT_SORT)
        payload = await _fetch_collection_pages(
            client,
            "/v1/dependencies/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=sort_params,
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def dependencies_get(
        dependency_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single dependency by id."""

        params = compose_params(
            filters={"id": [dependency_id]},
            take=1,
            sort=_resolve_sort(None, DEPENDENCY_DEFAULT_SORT),
        )

        payload = await client.get("/v1/dependencies/", params=params)

        dependencies = payload.get("data") or []
        if not dependencies:
            raise ValueError(f"No dependency found for id {dependency_id!r}")

        response = {"data": dependencies[0]}
        meta = payload.get("meta")
        if isinstance(meta, Mapping) and meta:
            response["meta"] = meta
        return response

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def dependencies_count(
        *,
        names: Sequence[str] | None = None,
        versions: Sequence[str] | None = None,
        name_and_versions: Sequence[str] | None = None,
        image_names: Sequence[str] | None = None,
        latest_versions: Sequence[str] | None = None,
        service_names: Sequence[str] | None = None,
        statuses: Sequence[str] | None = None,
        languages: Sequence[str] | None = None,
        last_seen: Sequence[float] | None = None,
        is_service_internet_facing: bool | None = None,
        vulnerability_ids: Sequence[str] | None = None,
    ) -> dict[str, object]:
        """Count dependencies matching filters.

        Returns:
        - data: integer total count
        """

        filters = _build_where_filters(
            name=names,
            version=versions,
            nameAndVersion=name_and_versions,
            imageName=image_names,
            latestVersion=latest_versions,
            serviceName=service_names,
            status=statuses,
            language=languages,
            lastSeen=last_seen,
            isServiceInternetFacing=is_service_internet_facing,
            vulnerabilities=vulnerability_ids,
        )

        params = compose_params(filters=filters)

        payload = await client.get("/v1/dependencies/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def dependencies_facets(
        *,
        fields: Sequence[DependencyField] | None = None,
        names: Sequence[str] | None = None,
        versions: Sequence[str] | None = None,
        name_and_versions: Sequence[str] | None = None,
        image_names: Sequence[str] | None = None,
        latest_versions: Sequence[str] | None = None,
        service_names: Sequence[str] | None = None,
        statuses: Sequence[str] | None = None,
        languages: Sequence[str] | None = None,
        last_seen: Sequence[float] | None = None,
        is_service_internet_facing: bool | None = None,
        vulnerability_ids: Sequence[str] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[DependencyField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for dependency objects."""

        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            name=names,
            version=versions,
            nameAndVersion=name_and_versions,
            imageName=image_names,
            latestVersion=latest_versions,
            serviceName=service_names,
            status=statuses,
            language=languages,
            lastSeen=last_seen,
            isServiceInternetFacing=is_service_internet_facing,
            vulnerabilities=vulnerability_ids,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, DEPENDENCY_DEFAULT_SORT),
            search=search,
        )

        payload = await client.get("/v1/dependencies/facets", params=params)
        return collection_response(payload)

    return {
        "dependencies_search": dependencies_search,
        "dependencies_get": dependencies_get,
        "dependencies_count": dependencies_count,
        "dependencies_facets": dependencies_facets,
    }


def register_downstream_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for a service's downstream connections."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def service_downstream_search(
        service_id: Annotated[str, Field(min_length=1)],
        kind: DownstreamKind,
        *,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[DownstreamSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """List what a single service connects to downstream.

        Answers "what does this service depend on / talk to" for one
        ``service_id``. Pick the connection ``kind``:

        - downstream-services: other services it calls. Fields: id, method,
          route, serviceName, apiType, cluster, namespaces, deploymentName,
          isFallback (true = reachable but no endpoint-level detail).
          Sortable: serviceName, method, route, apiType.
        - cloud-resources: cloud resources it uses. Fields: id, name, provider,
          region, type. Sortable: name, provider, region, type.
        - data-sources: databases it reads/writes. Fields: id, dbName, hostname,
          system. Sortable: dbName, hostname, system.
        - external-services: third-party/SaaS endpoints it calls. Fields: id,
          domain, name, iconName. Sortable: domain, name.

        Returns:
        - data: list of connection objects for the chosen kind
        - meta: query metadata (sort/paging)
        """
        path, default_sort, sortable = DOWNSTREAM_KINDS[kind]
        if sort:
            invalid = sorted({field for field, _ in sort if field not in sortable})
            if invalid:
                raise ValueError(
                    f"sort fields {invalid} are not valid for kind {kind!r}; "
                    f"valid fields: {sorted(sortable)}"
                )
        paging = _resolve_paging(skip, take, settings)
        payload = await _fetch_collection_pages(
            client,
            f"{path}/",
            filters={"serviceId": [service_id]},
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, default_sort),
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def service_downstream_count(
        service_id: Annotated[str, Field(min_length=1)],
        kind: DownstreamKind,
    ) -> dict[str, object]:
        """Count a service's downstream connections of the given kind.

        See ``service_downstream_search`` for the available kinds.

        Returns:
        - data: integer total count
        """
        path, _, _ = DOWNSTREAM_KINDS[kind]
        params = compose_params(filters={"serviceId": [service_id]})
        payload = await client.get(f"{path}/count", params=params)
        return scalar_response(payload)

    return {
        "service_downstream_search": service_downstream_search,
        "service_downstream_count": service_downstream_count,
    }


def register_data_sources_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for data sources (databases) and their tables."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def data_sources_search(
        *,
        ids: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        db_names: Sequence[str] | None = None,
        hostnames: Sequence[str] | None = None,
        data_sensitivities: Sequence[str] | None = None,
        is_sensitive: bool | None = None,
        is_ai_related: bool | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[DataSourceSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search data sources (databases) observed in your Miggo environment.

        Purpose: Answer where data lives and which stores hold sensitive or
        AI-accessed data. Findings reference data sources in their ``entities``;
        look them up here by that entity ``id``.

        Data fields:
        - id: data source ID (matches the data-source entity id on findings)
        - type: resource type ("data-source")
        - system: engine, e.g. postgres | mysql | dynamodb
        - dbName: database or instance name
        - hostname: host it was observed on
        - port: port it was observed on
        - dataSensitivity: sensitivity tags aggregated over its tables
          (PII | PCI | PHI | SECRET | TOKEN)
        - isSensitive: any sensitive data observed (nullable)
        - isAiRelated: observed being used by an AI workload (nullable)
        - firstSeen / createdAt / updatedAt: timestamps
        - evidence: inventory evidence keyed by tag (http requests, traces; deprecated in lists)
        - evidenceAvailability: sparse map of api_auth_status, internet_facing,
          is_ai_related to true when evidence exists; empty {} when none exists.
          Use data_sources_get to retrieve full evidence for one record.
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            system=systems,
            dbName=db_names,
            hostname=hostnames,
            dataSensitivity=data_sensitivities,
            isSensitive=is_sensitive,
            isAiRelated=is_ai_related,
        )

        payload = await _fetch_collection_pages(
            client,
            "/v1/data-sources/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, DATA_SOURCE_DEFAULT_SORT),
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def data_sources_get(
        data_source_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single data source by id.

        Includes full evidence and evidenceAvailability. Unknown or hidden IDs
        raise an error (the API answers 404).

        Returns:
        - data: DataSource object (see fields listed in data_sources_search)
        """
        payload = await client.get(
            "/v1/data-sources/single", params={"id": data_source_id}
        )
        return single_response(
            payload, resource_label="data source", record_id=data_source_id
        )

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def data_sources_count(
        *,
        ids: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        db_names: Sequence[str] | None = None,
        hostnames: Sequence[str] | None = None,
        data_sensitivities: Sequence[str] | None = None,
        is_sensitive: bool | None = None,
        is_ai_related: bool | None = None,
    ) -> dict[str, object]:
        """Count data sources matching filters.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            system=systems,
            dbName=db_names,
            hostname=hostnames,
            dataSensitivity=data_sensitivities,
            isSensitive=is_sensitive,
            isAiRelated=is_ai_related,
        )

        params = compose_params(filters=filters)
        payload = await client.get("/v1/data-sources/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def data_sources_facets(
        *,
        fields: Sequence[DataSourceField] | None = None,
        ids: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        db_names: Sequence[str] | None = None,
        hostnames: Sequence[str] | None = None,
        data_sensitivities: Sequence[str] | None = None,
        is_sensitive: bool | None = None,
        is_ai_related: bool | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[DataSourceSortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for data source objects.

        Returns:
        - data: object mapping fieldName -> list of string values
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            system=systems,
            dbName=db_names,
            hostname=hostnames,
            dataSensitivity=data_sensitivities,
            isSensitive=is_sensitive,
            isAiRelated=is_ai_related,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, DATA_SOURCE_DEFAULT_SORT),
            search=search,
        )
        payload = await client.get("/v1/data-sources/facets", params=params)
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def data_source_tables_search(
        data_source_id: Annotated[str, Field(min_length=1)],
        *,
        table_names: Sequence[str] | None = None,
        data_sensitivities: Sequence[str] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[DataSourceTableSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """List the tables observed in one data source.

        Purpose: Drill from a data source into the tables and columns actually
        accessed, and see which of them carry sensitive data.

        Data fields:
        - dataSourceId: parent data source ID
        - type: resource type ("data-source-table")
        - tableName: table name, unique within its data source
        - tableColumns: columns observed being accessed
        - dataSensitivity: sensitivity tags observed on this table
        - firstSeen: first observed timestamp
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            dataSourceId=[data_source_id],
            tableName=table_names,
            dataSensitivity=data_sensitivities,
        )

        payload = await _fetch_collection_pages(
            client,
            "/v1/data-sources/tables/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, DATA_SOURCE_TABLE_DEFAULT_SORT),
        )
        return collection_response(payload)

    return {
        "data_sources_search": data_sources_search,
        "data_sources_get": data_sources_get,
        "data_sources_count": data_sources_count,
        "data_sources_facets": data_sources_facets,
        "data_source_tables_search": data_source_tables_search,
    }


def register_domains_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for domains."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def domains_search(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        roots: Sequence[str] | None = None,
        service_names: Sequence[str] | None = None,
        edge_protections: Sequence[DomainEdgeProtection] | None = None,
        is_internet_facing: bool | None = None,
        is_ai_related: bool | None = None,
        integrations_types: Sequence[str] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[DomainSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search domains observed in your Miggo environment.

        Purpose: Map domain-level attack surface — which names resolve to the
        internet, what sits in front of them, and which service serves them.
        Findings reference domains in their ``entities``; look them up here by
        that entity ``id``. Cluster-internal names (``*.cluster.local``,
        ``*.svc``) and bare IPs are excluded by the API.

        Data fields:
        - id: domain ID (matches the domain entity id on findings)
        - type: resource type ("domain")
        - name: fully qualified domain name
        - root: registrable root domain
        - serviceName: a service observed serving this domain (nullable). One
          domain can be served by several; only the first is exposed.
        - edgeProtection: Protected | Proxied | Not Protected (nullable)
        - isInternetFacing: resolves to an internet-facing address
        - isAiRelated: observed being used by an AI workload (nullable)
        - integrationsTypes: integrations this domain was discovered through
        - dnsRecords: observed DNS records (name/type/content/origin). Returned
          but not filterable or sortable.
        - createdAt / updatedAt: timestamps
        - evidence: inventory evidence keyed by tag (deprecated in lists)
        - evidenceAvailability: sparse map of api_auth_status, internet_facing,
          is_ai_related to true when evidence exists; empty {} when none exists.
          Use domains_get to retrieve full evidence for one record.
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            root=roots,
            serviceName=service_names,
            edgeProtection=edge_protections,
            isInternetFacing=is_internet_facing,
            isAiRelated=is_ai_related,
            integrationsTypes=integrations_types,
        )

        payload = await _fetch_collection_pages(
            client,
            "/v1/domains/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, DOMAIN_DEFAULT_SORT),
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def domains_get(
        domain_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single domain by id.

        Includes full evidence and evidenceAvailability. Unknown or hidden IDs
        raise an error (the API answers 404).

        Returns:
        - data: Domain object (see fields listed in domains_search)
        """
        payload = await client.get("/v1/domains/single", params={"id": domain_id})
        return single_response(payload, resource_label="domain", record_id=domain_id)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def domains_count(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        roots: Sequence[str] | None = None,
        service_names: Sequence[str] | None = None,
        edge_protections: Sequence[DomainEdgeProtection] | None = None,
        is_internet_facing: bool | None = None,
        is_ai_related: bool | None = None,
        integrations_types: Sequence[str] | None = None,
    ) -> dict[str, object]:
        """Count domains matching filters.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            name=names,
            root=roots,
            serviceName=service_names,
            edgeProtection=edge_protections,
            isInternetFacing=is_internet_facing,
            isAiRelated=is_ai_related,
            integrationsTypes=integrations_types,
        )

        params = compose_params(filters=filters)
        payload = await client.get("/v1/domains/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def domains_facets(
        *,
        fields: Sequence[DomainField] | None = None,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        roots: Sequence[str] | None = None,
        service_names: Sequence[str] | None = None,
        edge_protections: Sequence[DomainEdgeProtection] | None = None,
        is_internet_facing: bool | None = None,
        is_ai_related: bool | None = None,
        integrations_types: Sequence[str] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[DomainSortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for domain objects.

        Returns:
        - data: object mapping fieldName -> list of string values
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            root=roots,
            serviceName=service_names,
            edgeProtection=edge_protections,
            isInternetFacing=is_internet_facing,
            isAiRelated=is_ai_related,
            integrationsTypes=integrations_types,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, DOMAIN_DEFAULT_SORT),
            search=search,
        )
        payload = await client.get("/v1/domains/facets", params=params)
        return collection_response(payload)

    return {
        "domains_search": domains_search,
        "domains_get": domains_get,
        "domains_count": domains_count,
        "domains_facets": domains_facets,
    }


def register_cloud_resources_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for cloud resources."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def cloud_resources_search(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        providers: Sequence[str] | None = None,
        regions: Sequence[str] | None = None,
        resource_types: Sequence[str] | None = None,
        cloud_services: Sequence[str] | None = None,
        is_ai_related: bool | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[CloudResourceSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search cloud resources observed in your Miggo environment.

        Purpose: Inventory the buckets, queues, databases and other provider
        resources services talk to. Findings reference cloud resources in their
        ``entities``; look them up here by that entity ``id``. For the resources
        one specific service uses, prefer ``service_downstream_search`` with
        kind ``cloud-resources``.

        Data fields:
        - id: cloud resource ID (matches the cloud-resource entity id on findings)
        - type: resource type ("cloud-resource")
        - name: resource name as reported by the provider
        - provider: cloud provider, e.g. AWS | GCP | Azure (nullable)
        - region: provider region, e.g. us-east-1 (nullable)
        - resourceType: provider-reported category, e.g. Database | Storage |
          Queue (nullable)
        - cloudService: provider service, e.g. s3 | rds | sqs
        - isAiRelated: observed being used by an AI workload (nullable)
        - lastSeen: last time an endpoint was seen talking to it (nullable)
        - createdAt / updatedAt: timestamps
        - evidence: inventory evidence keyed by tag (deprecated in lists)
        - evidenceAvailability: sparse map of api_auth_status, internet_facing,
          is_ai_related to true when evidence exists; empty {} when none exists.
          Use cloud_resources_get to retrieve full evidence for one record.
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            provider=providers,
            region=regions,
            resourceType=resource_types,
            cloudService=cloud_services,
            isAiRelated=is_ai_related,
        )

        payload = await _fetch_collection_pages(
            client,
            "/v1/cloud-resources/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, CLOUD_RESOURCE_DEFAULT_SORT),
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def cloud_resources_get(
        cloud_resource_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single cloud resource by id.

        Includes full evidence and evidenceAvailability. Unknown or hidden IDs
        raise an error (the API answers 404).

        Returns:
        - data: CloudResource object (see fields listed in cloud_resources_search)
        """
        payload = await client.get(
            "/v1/cloud-resources/single", params={"id": cloud_resource_id}
        )
        return single_response(
            payload, resource_label="cloud resource", record_id=cloud_resource_id
        )

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def cloud_resources_count(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        providers: Sequence[str] | None = None,
        regions: Sequence[str] | None = None,
        resource_types: Sequence[str] | None = None,
        cloud_services: Sequence[str] | None = None,
        is_ai_related: bool | None = None,
    ) -> dict[str, object]:
        """Count cloud resources matching filters.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            name=names,
            provider=providers,
            region=regions,
            resourceType=resource_types,
            cloudService=cloud_services,
            isAiRelated=is_ai_related,
        )

        params = compose_params(filters=filters)
        payload = await client.get("/v1/cloud-resources/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def cloud_resources_facets(
        *,
        fields: Sequence[CloudResourceField] | None = None,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        providers: Sequence[str] | None = None,
        regions: Sequence[str] | None = None,
        resource_types: Sequence[str] | None = None,
        cloud_services: Sequence[str] | None = None,
        is_ai_related: bool | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[CloudResourceSortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for cloud resource objects.

        Returns:
        - data: object mapping fieldName -> list of string values
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            provider=providers,
            region=regions,
            resourceType=resource_types,
            cloudService=cloud_services,
            isAiRelated=is_ai_related,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, CLOUD_RESOURCE_DEFAULT_SORT),
            search=search,
        )
        payload = await client.get("/v1/cloud-resources/facets", params=params)
        return collection_response(payload)

    return {
        "cloud_resources_search": cloud_resources_search,
        "cloud_resources_get": cloud_resources_get,
        "cloud_resources_count": cloud_resources_count,
        "cloud_resources_facets": cloud_resources_facets,
    }


def register_project_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools that expose Miggo project metadata."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def project_get() -> dict[str, object]:
        """Return metadata for the authenticated project.

        Purpose: Identify the current project context for scoping and display.

        Returns:
        - data: object with fields tenantId, projectId, projectName
        - status: optional HTTP status code from Miggo
        """
        payload = await client.get("/v1/project/")
        return collection_response(payload)

    return {"project_get": project_get}


def _register_integration_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
    *,
    prefix: str,
    path: str,
    resource_label: str,
    purpose: str,
    category_note: str,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register search/get/count/facets tools for one fixed-category integration route.

    Connectors, notification-channels, and ticketing-integrations all return
    the same ``tenantIntegrationPublicApi`` shape and share one filter/sort
    whitelist; the API pins ``category`` per route server-side, so it is
    neither filterable, sortable, nor exposed as a tool parameter here.
    """

    def build_filters(
        ids: Sequence[str] | None,
        names: Sequence[str] | None,
        systems: Sequence[str] | None,
        statuses: Sequence[IntegrationStatus] | None,
        last_executed_at: Sequence[float] | None,
        created_at: Sequence[float] | None,
    ) -> dict[str, list[object]]:
        return _build_where_filters(
            id=ids,
            name=names,
            system=systems,
            status=statuses,
            lastExecutedAt=last_executed_at,
            createdAt=created_at,
        )

    async def search(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        statuses: Sequence[IntegrationStatus] | None = None,
        last_executed_at: Sequence[float] | None = None,
        created_at: Sequence[float] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[IntegrationSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        paging = _resolve_paging(skip, take, settings)
        filters = build_filters(
            ids, names, systems, statuses, last_executed_at, created_at
        )

        payload = await _fetch_collection_pages(
            client,
            path,
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, INTEGRATION_DEFAULT_SORT),
        )
        return collection_response(payload)

    async def get(
        integration_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        params = compose_params(
            filters={"id": [integration_id]},
            take=1,
            sort=_resolve_sort(None, INTEGRATION_DEFAULT_SORT),
        )
        payload = await client.get(path, params=params)

        items = payload.get("data") or []
        if not items:
            raise ValueError(f"No {resource_label} found for id {integration_id!r}")

        response = {"data": items[0]}
        meta = payload.get("meta")
        if isinstance(meta, Mapping) and meta:
            response["meta"] = meta
        return response

    async def count(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        statuses: Sequence[IntegrationStatus] | None = None,
        last_executed_at: Sequence[float] | None = None,
        created_at: Sequence[float] | None = None,
    ) -> dict[str, object]:
        filters = build_filters(
            ids, names, systems, statuses, last_executed_at, created_at
        )
        params = compose_params(filters=filters)
        payload = await client.get(f"{path}count", params=params)
        return scalar_response(payload)

    async def facets(
        *,
        fields: Sequence[IntegrationField] | None = None,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        statuses: Sequence[IntegrationStatus] | None = None,
        last_executed_at: Sequence[float] | None = None,
        created_at: Sequence[float] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[IntegrationSortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        paging = _resolve_paging(skip, take, settings)
        filters = build_filters(
            ids, names, systems, statuses, last_executed_at, created_at
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, INTEGRATION_DEFAULT_SORT),
            search=search,
        )
        payload = await client.get(f"{path}facets", params=params)
        return collection_response(payload)

    search.__name__ = f"{prefix}_search"
    get.__name__ = f"{prefix}_get"
    count.__name__ = f"{prefix}_count"
    facets.__name__ = f"{prefix}_facets"

    search.__doc__ = (
        f"{purpose}\n\n"
        f"{category_note}\n\n"
        "Data fields:\n"
        "- id: integration ID\n"
        "- name: display name\n"
        "- system: integration system identifier, e.g. 'datadog', 'jira', 'slack'\n"
        "- category: fixed integration category for this tool (see above); not\n"
        "  filterable or sortable\n"
        "- status: live status (active | pending | errored | deactivated, nullable)\n"
        "- lastExecutedAt: last execution timestamp, epoch ms (nullable)\n"
        "- createdBy: creator identifier\n"
        "- createdAt / updatedAt: timestamps, epoch ms\n"
        "- errorDetails: error details when status is errored (nullable)\n"
        "- configParams: integration-specific configuration, e.g. a ticketing\n"
        "  integration's default project (object)"
    )
    get.__doc__ = (
        f"Fetch a single {resource_label} by id.\n\n"
        "Returns:\n"
        "- data: integration object (see fields listed in the search tool)"
    )
    count.__doc__ = (
        f"Count {resource_label}s matching filters.\n\n"
        "Returns:\n"
        "- data: integer total count"
    )
    facets.__doc__ = (
        f"Get possible field values for {resource_label} objects.\n\n"
        "Returns:\n"
        "- data: object mapping fieldName -> list of string values"
    )

    search = server.tool(name=f"{prefix}_search", annotations=_READ_ONLY_ANNOTATIONS)(
        search
    )
    get = server.tool(name=f"{prefix}_get", annotations=_READ_ONLY_ANNOTATIONS)(get)
    count = server.tool(name=f"{prefix}_count", annotations=_READ_ONLY_ANNOTATIONS)(
        count
    )
    facets = server.tool(name=f"{prefix}_facets", annotations=_READ_ONLY_ANNOTATIONS)(
        facets
    )

    return {
        f"{prefix}_search": search,
        f"{prefix}_get": get,
        f"{prefix}_count": count,
        f"{prefix}_facets": facets,
    }


def register_connectors_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for agentless connector integrations."""
    return _register_integration_tools(
        server,
        settings,
        client,
        prefix="connectors",
        path="/v1/connectors/",
        resource_label="connector",
        purpose=(
            "Search the agentless connectors configured for your Miggo tenant "
            "(cloud provider, APM/telemetry, edge protection, and CNAPP "
            "integrations). Use to confirm every intended connector is live."
        ),
        category_note=(
            "This tool only ever returns category APM | EDGE_PROTECTION | "
            "CLOUD_PROVIDER | CNAPP. Example systems: 'amazon-aws', "
            "'google-cloud', 'azure-cloud' (CLOUD_PROVIDER); 'cloudflare', "
            "'akamai' (EDGE_PROTECTION); 'datadog', 'newrelic', "
            "'opentelemetry' (APM); 'wiz' (CNAPP)."
        ),
    )


def register_notification_channels_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for notification-channel integrations."""
    return _register_integration_tools(
        server,
        settings,
        client,
        prefix="notification_channels",
        path="/v1/notification-channels/",
        resource_label="notification channel",
        purpose=(
            "Search the notification-channel integrations connected for your "
            "Miggo tenant (Slack, Microsoft Teams, Webhook)."
        ),
        category_note=(
            "This tool only ever returns category NOTIFICATIONS. Example "
            "systems: 'slack', 'microsoft-teams', 'webhook'."
        ),
    )


def register_ticketing_integrations_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for ticketing integrations."""
    return _register_integration_tools(
        server,
        settings,
        client,
        prefix="ticketing_integrations",
        path="/v1/ticketing-integrations/",
        resource_label="ticketing integration",
        purpose=(
            "Search the ticketing integrations configured for your Miggo "
            "tenant (for example, outbound Jira), including configParams "
            "(such as the default project) to confirm they point at the "
            "right project."
        ),
        category_note=(
            "This tool only ever returns category TICKETING. Example system: 'jira'."
        ),
    )


def register_sensors_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for aggregated sensor inventory."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def sensors_search(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        sensor_types: Sequence[str] | None = None,
        statuses: Sequence[SensorStatus] | None = None,
        created_at: Sequence[float] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[SensorSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search the sensors deployed for your Miggo tenant, aggregated by
        name, system, and sensor type, each with a computed, staleness-aware
        current status. Use ``sensor_nodes_search`` for the individual node
        instances backing each sensor.

        Data fields:
        - id: an ID from within the group (not stable across groupings)
        - name: sensor name
        - system: sensor system, e.g. 'kubernetes' (default)
        - sensorType: sensor type
        - version: latest observed version within the group (nullable)
        - versionReleaseDate: release timestamp of that version, epoch ms
          (nullable)
        - status: current status computed from time elapsed since the most
          recently updated node in the group — active | pending | error |
          not_responding | inactive | disconnected (nullable). Not a
          self-reported value; it reflects live staleness against the same
          thresholds used by the Miggo UI.
        - createdAt: earliest createdAt in the group, epoch ms
        - updatedAt: latest updatedAt in the group, epoch ms

        Note: groups where every node has been silent for 7+ days are
        excluded entirely from this aggregated view (they still show up
        individually, as disconnected, via ``sensor_nodes_search``).
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            system=systems,
            sensorType=sensor_types,
            status=statuses,
            createdAt=created_at,
        )

        payload = await _fetch_collection_pages(
            client,
            "/v1/sensors/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, SENSOR_DEFAULT_SORT),
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def sensors_get(
        sensor_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single aggregated sensor group by id.

        Returns:
        - data: sensor object (see fields listed in sensors_search)
        """
        params = compose_params(
            filters={"id": [sensor_id]},
            take=1,
            sort=_resolve_sort(None, SENSOR_DEFAULT_SORT),
        )
        payload = await client.get("/v1/sensors/", params=params)

        sensors = payload.get("data") or []
        if not sensors:
            raise ValueError(f"No sensor found for id {sensor_id!r}")

        response = {"data": sensors[0]}
        meta = payload.get("meta")
        if isinstance(meta, Mapping) and meta:
            response["meta"] = meta
        return response

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def sensors_count(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        sensor_types: Sequence[str] | None = None,
        statuses: Sequence[SensorStatus] | None = None,
        created_at: Sequence[float] | None = None,
    ) -> dict[str, object]:
        """Count aggregated sensor groups matching filters.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            name=names,
            system=systems,
            sensorType=sensor_types,
            status=statuses,
            createdAt=created_at,
        )
        params = compose_params(filters=filters)
        payload = await client.get("/v1/sensors/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def sensors_facets(
        *,
        fields: Sequence[SensorField] | None = None,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        sensor_types: Sequence[str] | None = None,
        statuses: Sequence[SensorStatus] | None = None,
        created_at: Sequence[float] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[SensorSortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for aggregated sensor objects.

        Returns:
        - data: object mapping fieldName -> list of string values
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            system=systems,
            sensorType=sensor_types,
            status=statuses,
            createdAt=created_at,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, SENSOR_DEFAULT_SORT),
            search=search,
        )
        payload = await client.get("/v1/sensors/facets", params=params)
        return collection_response(payload)

    return {
        "sensors_search": sensors_search,
        "sensors_get": sensors_get,
        "sensors_count": sensors_count,
        "sensors_facets": sensors_facets,
    }


def register_sensor_nodes_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for individual sensor node instances."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def sensor_nodes_search(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        nodes: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        sensor_types: Sequence[str] | None = None,
        statuses: Sequence[SensorStatus] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[SensorNodeSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search the individual sensor node instances deployed for your
        Miggo tenant. Use this to diff sensor coverage against your own node
        inventory, or to drill from an aggregated ``sensors_search`` group
        into its actual nodes.

        Data fields:
        - id: node ID
        - name: sensor name this node belongs to
        - node: this node's hostname/identifier
        - system: sensor system, e.g. 'kubernetes'
        - sensorType: sensor type
        - status: this node's current status, computed from time elapsed
          since its own last update — active | pending | error |
          not_responding | inactive | disconnected. Not a self-reported
          value; it reflects live staleness against the same thresholds used
          by the Miggo UI.
        - createdAt / updatedAt: timestamps, epoch ms

        Note: unlike ``sensors_search``, nodes silent for 7+ days remain
        visible here individually, with status 'disconnected'.
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            node=nodes,
            system=systems,
            sensorType=sensor_types,
            status=statuses,
        )

        payload = await _fetch_collection_pages(
            client,
            "/v1/sensors/nodes/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, SENSOR_NODE_DEFAULT_SORT),
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def sensor_nodes_get(
        node_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single sensor node instance by id.

        Returns:
        - data: sensor node object (see fields listed in sensor_nodes_search)
        """
        params = compose_params(
            filters={"id": [node_id]},
            take=1,
            sort=_resolve_sort(None, SENSOR_NODE_DEFAULT_SORT),
        )
        payload = await client.get("/v1/sensors/nodes/", params=params)

        nodes = payload.get("data") or []
        if not nodes:
            raise ValueError(f"No sensor node found for id {node_id!r}")

        response = {"data": nodes[0]}
        meta = payload.get("meta")
        if isinstance(meta, Mapping) and meta:
            response["meta"] = meta
        return response

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def sensor_nodes_count(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        nodes: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        sensor_types: Sequence[str] | None = None,
        statuses: Sequence[SensorStatus] | None = None,
    ) -> dict[str, object]:
        """Count sensor node instances matching filters.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            name=names,
            node=nodes,
            system=systems,
            sensorType=sensor_types,
            status=statuses,
        )
        params = compose_params(filters=filters)
        payload = await client.get("/v1/sensors/nodes/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def sensor_nodes_facets(
        *,
        fields: Sequence[SensorNodeField] | None = None,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        nodes: Sequence[str] | None = None,
        systems: Sequence[str] | None = None,
        sensor_types: Sequence[str] | None = None,
        statuses: Sequence[SensorStatus] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[SensorNodeSortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for sensor node objects.

        Returns:
        - data: object mapping fieldName -> list of string values
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            node=nodes,
            system=systems,
            sensorType=sensor_types,
            status=statuses,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, SENSOR_NODE_DEFAULT_SORT),
            search=search,
        )
        payload = await client.get("/v1/sensors/nodes/facets", params=params)
        return collection_response(payload)

    return {
        "sensor_nodes_search": sensor_nodes_search,
        "sensor_nodes_get": sensor_nodes_get,
        "sensor_nodes_count": sensor_nodes_count,
        "sensor_nodes_facets": sensor_nodes_facets,
    }


def register_access_keys_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register tools for access-key metadata."""

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def access_keys_search(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        statuses: Sequence[AccessKeyStatus] | None = None,
        created_at: Sequence[float] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[AccessKeySortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search the access keys issued for your Miggo tenant. Never returns
        key material.

        Data fields:
        - id: access key ID
        - name: display name
        - status: this key's status (ACTIVE | INACTIVE | DELETED | SUSPENDED)
        - tenantStatus: the owning tenant's status (ACTIVE | SUSPENDED |
          SUSPENDED_NO_INGESTION | PENDING_DELETION | DELETED); selectable
          but not filterable or sortable
        - createdAt: created timestamp, epoch ms

        Note: owner, last-used, and scope metadata are not tracked here.
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            status=statuses,
            createdAt=created_at,
        )

        payload = await _fetch_collection_pages(
            client,
            "/v1/access-keys/",
            filters=filters,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, ACCESS_KEY_DEFAULT_SORT),
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def access_keys_get(
        access_key_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single access key by id.

        Returns:
        - data: access key object (see fields listed in access_keys_search)
        """
        params = compose_params(
            filters={"id": [access_key_id]},
            take=1,
            sort=_resolve_sort(None, ACCESS_KEY_DEFAULT_SORT),
        )
        payload = await client.get("/v1/access-keys/", params=params)

        access_keys = payload.get("data") or []
        if not access_keys:
            raise ValueError(f"No access key found for id {access_key_id!r}")

        response = {"data": access_keys[0]}
        meta = payload.get("meta")
        if isinstance(meta, Mapping) and meta:
            response["meta"] = meta
        return response

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def access_keys_count(
        *,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        statuses: Sequence[AccessKeyStatus] | None = None,
        created_at: Sequence[float] | None = None,
    ) -> dict[str, object]:
        """Count access keys matching filters.

        Returns:
        - data: integer total count
        """
        filters = _build_where_filters(
            id=ids,
            name=names,
            status=statuses,
            createdAt=created_at,
        )
        params = compose_params(filters=filters)
        payload = await client.get("/v1/access-keys/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def access_keys_facets(
        *,
        fields: Sequence[AccessKeyField] | None = None,
        ids: Sequence[str] | None = None,
        names: Sequence[str] | None = None,
        statuses: Sequence[AccessKeyStatus] | None = None,
        created_at: Sequence[float] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[AccessKeySortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for access key objects.

        Returns:
        - data: object mapping fieldName -> list of string values
        """
        paging = _resolve_paging(skip, take, settings)
        filters = _build_where_filters(
            id=ids,
            name=names,
            status=statuses,
            createdAt=created_at,
        )

        params = compose_params(
            filters=filters,
            fields=fields,
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, ACCESS_KEY_DEFAULT_SORT),
            search=search,
        )
        payload = await client.get("/v1/access-keys/facets", params=params)
        return collection_response(payload)

    return {
        "access_keys_search": access_keys_search,
        "access_keys_get": access_keys_get,
        "access_keys_count": access_keys_count,
        "access_keys_facets": access_keys_facets,
    }


def register_waf_rules_tools(
    server: FastMCP,
    settings: PublicServerSettings,
    client: MiggoPublicClient,
) -> dict[str, Callable[..., Awaitable[dict[str, object]]]]:
    """Register read-only tools for the project's generated WAF rules."""

    def filters_for(
        ids: Sequence[str] | None,
        vuln_ids: Sequence[str] | None,
        providers: Sequence[str] | None,
        severities: Sequence[str] | None,
        statuses: Sequence[str] | None,
        created_at: Sequence[float] | None,
    ) -> dict[str, list[object]]:
        return _build_where_filters(
            id=ids,
            vulnId=vuln_ids,
            provider=providers,
            severity=severities,
            status=statuses,
            createdAt=created_at,
        )

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def waf_rules_search(
        *,
        ids: Sequence[str] | None = None,
        vuln_ids: Sequence[str] | None = None,
        providers: Sequence[str] | None = None,
        severities: Sequence[str] | None = None,
        statuses: Sequence[str] | None = None,
        created_at: Sequence[float] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[WafRuleSortField, SortDirection]] | None = None,
    ) -> dict[str, object]:
        """Search the project's WAF rules: one per vulnerability and WAF
        provider, with deployable rule JSON. Read-only.

        Filters:
        - vuln_ids: CVE / vulnerability ids, e.g. CVE-2024-3094
        - providers: WAF provider: aws | cloudflare | akamai | f5
        - severities: lower-case: critical | high | medium | low | info
        - statuses: display status, e.g. READY | FAILED_TECHNICAL

        Data fields:
        - id, vulnId, provider, title, severity, status, createdAt
        - wafRules: deployable variants, recommended first. Each has id, name,
          ruleName (deploy under it, e.g. MIG-WR-CVE-2021-44228, so Miggo can
          match its traffic), variant, isRecommended, version, rule (the rule
          in the provider's own format), wcu, and placeholderKeys ({key, name};
          replace each before deploying)
        """
        paging = _resolve_paging(skip, take, settings)
        payload = await _fetch_collection_pages(
            client,
            "/v1/waf-rules/",
            filters=filters_for(
                ids,
                vuln_ids,
                providers,
                severities,
                statuses,
                created_at,
            ),
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, WAF_RULE_DEFAULT_SORT),
        )
        return collection_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def waf_rules_get(
        waf_rule_id: Annotated[str, Field(min_length=1)],
    ) -> dict[str, object]:
        """Fetch a single WAF rule by id, with its deployable variants.

        Returns:
        - data: WAF rule object (see fields listed in waf_rules_search)
        """
        params = compose_params(filters={"id": [waf_rule_id]}, take=1)
        payload = await client.get("/v1/waf-rules/", params=params)

        rules = payload.get("data") or []
        if not rules:
            raise ValueError(f"No WAF rule found for id {waf_rule_id!r}")

        response = {"data": rules[0]}
        meta = payload.get("meta")
        if isinstance(meta, Mapping) and meta:
            response["meta"] = meta
        return response

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def waf_rules_count(
        *,
        ids: Sequence[str] | None = None,
        vuln_ids: Sequence[str] | None = None,
        providers: Sequence[str] | None = None,
        severities: Sequence[str] | None = None,
        statuses: Sequence[str] | None = None,
        created_at: Sequence[float] | None = None,
    ) -> dict[str, object]:
        """Count WAF rules matching filters (see waf_rules_search).

        Returns:
        - data: integer total count
        """
        params = compose_params(
            filters=filters_for(
                ids,
                vuln_ids,
                providers,
                severities,
                statuses,
                created_at,
            )
        )
        payload = await client.get("/v1/waf-rules/count", params=params)
        return scalar_response(payload)

    @server.tool(annotations=_READ_ONLY_ANNOTATIONS)
    async def waf_rules_facets(
        *,
        fields: Sequence[WafRuleField] | None = None,
        ids: Sequence[str] | None = None,
        vuln_ids: Sequence[str] | None = None,
        providers: Sequence[str] | None = None,
        severities: Sequence[str] | None = None,
        statuses: Sequence[str] | None = None,
        created_at: Sequence[float] | None = None,
        skip: Skip = None,
        take: Take = None,
        sort: Sequence[tuple[WafRuleSortField, SortDirection]] | None = None,
        search: Annotated[str | None, Field(min_length=1)] = None,
    ) -> dict[str, object]:
        """Get possible field values for WAF rule objects.

        Returns:
        - data: object mapping fieldName -> list of string values
        """
        paging = _resolve_paging(skip, take, settings)
        params = compose_params(
            filters=filters_for(
                ids,
                vuln_ids,
                providers,
                severities,
                statuses,
                created_at,
            ),
            skip=paging.skip,
            take=paging.take,
            sort=_resolve_sort(sort, WAF_RULE_DEFAULT_SORT),
            search=search,
        )
        return await _fetch_facets(
            client, "/v1/waf-rules/facets", params, fields or get_args(WafRuleField)
        )

    return {
        "waf_rules_search": waf_rules_search,
        "waf_rules_get": waf_rules_get,
        "waf_rules_count": waf_rules_count,
        "waf_rules_facets": waf_rules_facets,
    }


async def _fetch_facets(
    client: MiggoPublicClient,
    path: str,
    params: Mapping[str, str],
    fields: Sequence[str],
) -> dict[str, object]:
    """Fetch facets one field per request and merge the ``data`` maps.

    ``status``/``meta`` come from the first response.

    The public API rejects a missing or multi-valued ``fields`` param with 400.
    """
    payloads = await asyncio.gather(
        *(client.get(path, params={**params, "fields": field}) for field in fields)
    )
    data: dict[str, object] = {}
    for payload in payloads:
        data.update(payload.get("data") or {})
    return collection_response({**payloads[0], "data": data})


def _build_where_filters(**field_values: object) -> dict[str, list[object]]:
    """Translate keyword arguments into Miggo ``where`` filters."""
    filters: dict[str, list[object]] = {}
    for field, value in field_values.items():
        normalized = _normalize_sequence(value)
        if normalized:
            filters[field] = normalized
    return filters


def _normalize_sequence(value: object) -> list[object] | None:
    if value is None:
        return None
    if isinstance(value, str | bytes):
        return [value]
    if isinstance(value, Sequence):
        items = [item for item in value if item is not None]
        return items or None
    return [value]


class _Paging:
    __slots__ = ("skip", "take")

    def __init__(self, skip: int, take: int) -> None:
        self.skip = skip
        self.take = take


def _resolve_paging(
    skip: int | None,
    take: int | None,
    settings: PublicServerSettings,
) -> _Paging:
    resolved_skip = settings.default_skip if skip is None else skip
    resolved_take = settings.default_take if take is None else take
    return _Paging(resolved_skip, resolved_take)


async def _fetch_collection_pages(
    client: MiggoPublicClient,
    path: str,
    *,
    filters: Mapping[str, object] | None = None,
    skip: int,
    take: int,
    sort: Sequence[Sequence[str]] | None = None,
    search: str | None = None,
    fields: Sequence[str] | None = None,
    extra: Mapping[str, object] | None = None,
) -> dict[str, Any]:
    """Fetch a Miggo collection endpoint honoring ``take`` via client-side paging."""
    if take <= 0:
        return {
            "data": [],
            "meta": {
                "query": {
                    "skip": skip,
                    "take": take,
                    "pagesFetched": 0,
                    "fetched": 0,
                }
            },
        }

    remaining = take
    next_skip = skip
    collected: list[Any] = []
    aggregated_meta: dict[str, Any] | None = None
    status_value: Any = None
    pages = 0

    while remaining > 0:
        chunk_take = min(API_MAX_PAGE_SIZE, remaining)
        params = compose_params(
            filters=filters,
            skip=next_skip,
            take=chunk_take,
            sort=sort,
            search=search,
            fields=fields,
            extra=extra,
        )
        payload = await client.get(path, params=params)
        data = payload.get("data")
        if not isinstance(data, list):
            return payload

        collected.extend(data)

        page_status = payload.get("status")
        if page_status is not None:
            status_value = page_status

        meta = payload.get("meta")
        if aggregated_meta is None:
            aggregated_meta = dict(meta) if isinstance(meta, Mapping) else {}
        elif isinstance(meta, Mapping):
            for key, value in meta.items():
                aggregated_meta.setdefault(key, value)

        pages += 1
        count = len(data)
        remaining -= count
        if remaining <= 0:
            break
        if count < chunk_take:
            break
        next_skip += count

    meta_out: dict[str, Any] = {}
    if aggregated_meta:
        meta_out = dict(aggregated_meta)
    query_meta = meta_out.get("query")
    if isinstance(query_meta, Mapping):
        query_meta = dict(query_meta)
    else:
        query_meta = {}
    query_meta.update(
        {
            "skip": skip,
            "take": take,
            "pagesFetched": pages,
            "fetched": len(collected),
        }
    )
    meta_out["query"] = query_meta

    result: dict[str, Any] = {"data": collected}
    if meta_out:
        result["meta"] = meta_out
    if status_value is not None:
        result["status"] = status_value
    return result


def _resolve_sort(
    sort: Sequence[tuple[str, SortDirection]] | None,
    default_pairs: Sequence[tuple[str, str]] | None,
) -> Sequence[Sequence[str]] | None:
    if sort:
        return [[field, direction] for field, direction in sort]
    if default_pairs:
        return [[field, direction] for field, direction in default_pairs]
    return None


def _parse_default_sort(value: str | None) -> list[tuple[str, str]]:
    if not value:
        return []
    tokens = [token for token in value.split(",") if token]
    return list(zip(tokens[::2], tokens[1::2], strict=False))


__all__ = [
    "register_access_keys_tools",
    "register_all_tools",
    "register_cloud_resources_tools",
    "register_connectors_tools",
    "register_data_sources_tools",
    "register_dependencies_tools",
    "register_domains_tools",
    "register_downstream_tools",
    "register_endpoints_tools",
    "register_findings_tools",
    "register_notification_channels_tools",
    "register_project_tools",
    "register_sensor_nodes_tools",
    "register_sensors_tools",
    "register_services_tools",
    "register_ticketing_integrations_tools",
    "register_third_parties_tools",
    "register_vulnerabilities_tools",
    "register_waf_rules_tools",
]
