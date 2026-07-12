# SAP OData Metadata Documentation

This document summarizes the entities and fields discovered from the live SAP S/4HANA OData metadata.

## Entity: `POInvoicingPlanItem_Type`
- **Primary Key**: `PurchaseOrder, PurchaseOrderItem, InvoicingPlanItem, InvoicingPlan`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| InvoicingPlan | `Edm.String` | No | 10 |
| InvoicingPlanAmount | `Edm.Decimal` | No | - |
| InvoicingPlanInvoicingDate | `Edm.Date` | Yes | - |
| InvoicingPlanItem | `Edm.String` | No | 6 |
| InvoicingPlanSettlementFromDte | `Edm.Date` | Yes | - |
| InvoicingPlanSettlementToDte | `Edm.Date` | Yes | - |
| Plant | `Edm.String` | No | 4 |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchaseOrderItem | `Edm.String` | No | 5 |
| PurchaseOrderType | `Edm.String` | No | 4 |
| PurchasingGroup | `Edm.String` | No | 3 |
| PurchasingOrganization | `Edm.String` | No | 4 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_purchaseorder_2.v0001.SAP__Message)` | No | - |
| TransactionCurrency | `Edm.String` | No | 3 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrder | `PurchaseOrder_Type` | No |
| _PurchaseOrderInvoicingPlan | `PurchaseOrderInvoicingPlan_Type` | No |
| _PurchaseOrderItem | `PurchaseOrderItem_Type` | No |

---

## Entity: `POSubcontractingComponent_Type`
- **Primary Key**: `PurchaseOrder, PurchaseOrderItem, ScheduleLine, ReservationItem, RecordType`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| AccountAssignmentCategory | `Edm.String` | No | 1 |
| BOMItemCategory | `Edm.String` | No | 1 |
| BOMItemDescription | `Edm.String` | No | 40 |
| BOMItemText2 | `Edm.String` | No | 40 |
| BaseUnit | `Edm.String` | No | 3 |
| Batch | `Edm.String` | No | 10 |
| BillOfMaterialItemNumber | `Edm.String` | No | 4 |
| ChangeNumber | `Edm.String` | No | 12 |
| ComponentScrapInPercent | `Edm.Decimal` | No | - |
| ConsumptionPosting | `Edm.String` | No | 1 |
| DebitCreditCode | `Edm.String` | No | 1 |
| EntryUnit | `Edm.String` | No | 3 |
| FormulaKey | `Edm.String` | No | 2 |
| InventorySpecialStockType | `Edm.String` | No | 1 |
| InventorySpecialStockValnType | `Edm.String` | No | 1 |
| IsBulkMaterialComponent | `Edm.Boolean` | No | - |
| IsMaterialProvision | `Edm.Boolean` | No | - |
| IsNetScrap | `Edm.Boolean` | No | - |
| LatestRequirementDate | `Edm.Date` | Yes | - |
| LeadTimeOffset | `Edm.Decimal` | No | - |
| Material | `Edm.String` | No | 18 |
| MaterialCompIsVariableSized | `Edm.Boolean` | No | - |
| MaterialComponentIsPhantomItem | `Edm.Boolean` | No | - |
| MaterialProvisionType | `Edm.String` | No | 1 |
| MaterialQtyToBaseQtyDnmntr | `Edm.Decimal` | No | - |
| MaterialQtyToBaseQtyNmrtr | `Edm.Decimal` | No | - |
| MaterialRevisionLevel | `Edm.String` | No | 2 |
| MatlCompFreeDefinedAttribute | `Edm.String` | No | 10 |
| OperationScrapInPercent | `Edm.Decimal` | No | - |
| OrderLevelValue | `Edm.String` | No | 2 |
| OrderPathValue | `Edm.String` | No | 2 |
| Plant | `Edm.String` | No | 4 |
| ProductionSupplyArea | `Edm.String` | No | 10 |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchaseOrderItem | `Edm.String` | No | 5 |
| QuantityDistributionKey | `Edm.String` | No | 4 |
| QuantityInEntryUnit | `Edm.Decimal` | No | - |
| QuantityIsFixed | `Edm.Boolean` | No | - |
| RecordType | `Edm.String` | No | 1 |
| RequiredQuantity | `Edm.Decimal` | No | - |
| RequirementDate | `Edm.Date` | Yes | - |
| RequirementTime | `Edm.TimeOfDay` | No | - |
| Reservation | `Edm.String` | No | 10 |
| ReservationIsFinallyIssued | `Edm.Boolean` | No | - |
| ReservationItem | `Edm.String` | No | 4 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_purchaseorder_2.v0001.SAP__Message)` | No | - |
| ScheduleLine | `Edm.String` | No | 4 |
| Size1 | `Edm.Decimal` | No | - |
| Size2 | `Edm.Decimal` | No | - |
| Size3 | `Edm.Decimal` | No | - |
| StorageLocation | `Edm.String` | No | 4 |
| UnitOfMeasureForSize1To3 | `Edm.String` | No | 3 |
| VariableSizeComponentQuantity | `Edm.Decimal` | No | - |
| VariableSizeComponentUnit | `Edm.String` | No | 3 |
| VariableSizeItemQuantity | `Edm.Decimal` | No | - |
| VariableSizeItemUnit | `Edm.String` | No | 3 |
| WithdrawnQuantity | `Edm.Decimal` | No | - |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrder | `PurchaseOrder_Type` | No |
| _PurchaseOrderItem | `PurchaseOrderItem_Type` | No |
| _ScheduleLine | `PurchaseOrderScheduleLine_Type` | No |

---

## Entity: `PurOrderItemDeliveryAddress_Type`
- **Primary Key**: `PurchaseOrder, PurchaseOrderItem, DeliveryAddressID`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| AddressID | `Edm.String` | No | 10 |
| AddressPersonID | `Edm.String` | No | 10 |
| AddressRepresentationCode | `Edm.String` | No | 1 |
| AddressSearchTerm1 | `Edm.String` | No | 20 |
| AddressSearchTerm2 | `Edm.String` | No | 20 |
| AddressTimeZone | `Edm.String` | No | 6 |
| AddresseeFullName | `Edm.String` | No | 80 |
| Building | `Edm.String` | No | 20 |
| CareOfName | `Edm.String` | No | 40 |
| CityName | `Edm.String` | No | 40 |
| CompanyPostalCode | `Edm.String` | No | 10 |
| CorrespondenceLanguage | `Edm.String` | No | 2 |
| Country | `Edm.String` | No | 3 |
| DeliveryAddressID | `Edm.String` | No | 10 |
| DeliveryServiceNumber | `Edm.String` | No | 10 |
| DeliveryServiceTypeCode | `Edm.String` | No | 4 |
| DistrictName | `Edm.String` | No | 40 |
| EmailAddress | `Edm.String` | No | 241 |
| Floor | `Edm.String` | No | 10 |
| FormOfAddress | `Edm.String` | No | 4 |
| HouseNumber | `Edm.String` | No | 10 |
| HouseNumberSupplementText | `Edm.String` | No | 10 |
| OrganizationName1 | `Edm.String` | No | 40 |
| OrganizationName2 | `Edm.String` | No | 40 |
| OrganizationName3 | `Edm.String` | No | 40 |
| OrganizationName4 | `Edm.String` | No | 40 |
| POBox | `Edm.String` | No | 10 |
| POBoxDeviatingCityName | `Edm.String` | No | 40 |
| POBoxDeviatingCountry | `Edm.String` | No | 3 |
| POBoxDeviatingRegion | `Edm.String` | No | 3 |
| POBoxIsWithoutNumber | `Edm.Boolean` | No | - |
| POBoxLobbyName | `Edm.String` | No | 40 |
| POBoxPostalCode | `Edm.String` | No | 10 |
| PostalCode | `Edm.String` | No | 10 |
| PrfrdCommMediumType | `Edm.String` | No | 3 |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchaseOrderItem | `Edm.String` | No | 5 |
| Region | `Edm.String` | No | 3 |
| RegionalStructureCheckStatus | `Edm.String` | No | 1 |
| RoomNumber | `Edm.String` | No | 10 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_purchaseorder_2.v0001.SAP__Message)` | No | - |
| StreetName | `Edm.String` | No | 60 |
| StreetPrefixName1 | `Edm.String` | No | 40 |
| StreetPrefixName2 | `Edm.String` | No | 40 |
| StreetSuffixName1 | `Edm.String` | No | 40 |
| StreetSuffixName2 | `Edm.String` | No | 40 |
| TaxJurisdiction | `Edm.String` | No | 15 |
| TransportZone | `Edm.String` | No | 10 |
| VillageName | `Edm.String` | No | 40 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrder | `PurchaseOrder_Type` | No |
| _PurchaseOrderItem | `PurchaseOrderItem_Type` | No |

---

## Entity: `PurOrderItemPricingElement_Type`
- **Primary Key**: `PurchaseOrder, PurchaseOrderItem, PricingDocument, PricingDocumentItem, PricingProcedureStep, PricingProcedureCounter`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| AccessNumberOfAccessSequence | `Edm.String` | No | 3 |
| AccountKeyForGLAccount | `Edm.String` | No | 3 |
| AccrualsGLAccount | `Edm.String` | No | 10 |
| AcctKeyForAccrualsGLAccount | `Edm.String` | No | 3 |
| BillingPriceSource | `Edm.String` | No | 1 |
| CndnIsRelevantForIntcoBilling | `Edm.Boolean` | No | - |
| CndnIsRelevantForInvoiceList | `Edm.Boolean` | No | - |
| CndnIsRelevantForLimitValue | `Edm.Boolean` | No | - |
| CndnRoundingOffDiffAmount | `Edm.Decimal` | No | - |
| ConditionAcctAssgmtRelevance | `Edm.String` | No | 1 |
| ConditionAdjustedQuantity | `Edm.Decimal` | No | - |
| ConditionAlternativeCurrency | `Edm.String` | No | 3 |
| ConditionAmount | `Edm.Decimal` | No | - |
| ConditionAmountInLocalCrcy | `Edm.Decimal` | No | - |
| ConditionAmountLimitExceeded | `Edm.String` | No | 1 |
| ConditionApplication | `Edm.String` | No | 2 |
| ConditionBaseAmount | `Edm.Decimal` | No | - |
| ConditionBaseValue | `Edm.Decimal` | No | - |
| ConditionBaseValueIntlUnit | `Edm.String` | No | 5 |
| ConditionBaseValueUnit | `Edm.String` | No | 5 |
| ConditionBasisLimitExceeded | `Edm.String` | No | 1 |
| ConditionByteSequence | `Edm.Binary` | No | 2 |
| ConditionCalculationType | `Edm.String` | No | 3 |
| ConditionCategory | `Edm.String` | No | 1 |
| ConditionClass | `Edm.String` | No | 1 |
| ConditionControl | `Edm.String` | No | 1 |
| ConditionCurrency | `Edm.String` | No | 3 |
| ConditionInactiveReason | `Edm.String` | No | 1 |
| ConditionIsDeletable | `Edm.Boolean` | No | - |
| ConditionIsForConfiguration | `Edm.Boolean` | No | - |
| ConditionIsForStatistics | `Edm.Boolean` | No | - |
| ConditionIsManuallyChanged | `Edm.Boolean` | No | - |
| ConditionMatrixMaintRelevance | `Edm.String` | No | 1 |
| ConditionOrigin | `Edm.String` | No | 1 |
| ConditionQuantity | `Edm.Decimal` | No | - |
| ConditionQuantityUnit | `Edm.String` | No | 3 |
| ConditionRateAmount | `Edm.Decimal` | No | - |
| ConditionRateRatio | `Edm.Decimal` | No | - |
| ConditionRateRatioUnit | `Edm.String` | No | 3 |
| ConditionRateValueIntlUnit | `Edm.String` | No | 5 |
| ConditionRateValueUnit | `Edm.String` | No | 5 |
| ConditionRecord | `Edm.String` | No | 10 |
| ConditionScaleBasisCurrency | `Edm.String` | No | 3 |
| ConditionScaleBasisUnit | `Edm.String` | No | 3 |
| ConditionScaleBasisValue | `Edm.Decimal` | No | - |
| ConditionSequentialNumber | `Edm.String` | No | 3 |
| ConditionToBaseQtyDnmntr | `Edm.Decimal` | No | - |
| ConditionToBaseQtyNmrtr | `Edm.Decimal` | No | - |
| ConditionType | `Edm.String` | No | 4 |
| ConditionTypeName | `Edm.String` | No | 30 |
| ConfigblParametersAndFormulas | `Edm.Guid` | Yes | - |
| CumulatedConditionBasisValue | `Edm.Decimal` | No | - |
| CustomerRebateRecipient | `Edm.String` | No | 10 |
| FactorForConditionBasisValue | `Edm.Double` | No | - |
| FreightSupplier | `Edm.String` | No | 10 |
| GLAccount | `Edm.String` | No | 10 |
| IsGroupCondition | `Edm.Boolean` | No | - |
| IsRelevantForAccrual | `Edm.Boolean` | No | - |
| PeriodFactorForCndnBasisValue | `Edm.Double` | No | - |
| PrcgProcedureCounterForHeader | `Edm.String` | No | 3 |
| PriceConditionDeterminationDte | `Edm.Date` | Yes | - |
| PriceDetnExchangeRate | `Edm.Decimal` | No | - |
| PricingDocument | `Edm.String` | No | 10 |
| PricingDocumentItem | `Edm.String` | No | 6 |
| PricingProcedure | `Edm.String` | No | 6 |
| PricingProcedureCounter | `Edm.String` | No | 3 |
| PricingProcedureStep | `Edm.String` | No | 3 |
| PricingScaleBasis | `Edm.String` | No | 3 |
| PricingScaleType | `Edm.String` | No | 1 |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchaseOrderItem | `Edm.String` | No | 5 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_purchaseorder_2.v0001.SAP__Message)` | No | - |
| StructureCondition | `Edm.String` | No | 1 |
| SuperordinateDocument | `Edm.String` | No | 32 |
| SuperordinateDocumentItem | `Edm.String` | No | 70 |
| TaxCode | `Edm.String` | No | 2 |
| TaxCodeName | `Edm.String` | No | 50 |
| TaxJurisdictionLevel | `Edm.String` | No | 1 |
| TransactionCurrency | `Edm.String` | No | 3 |
| VariantCondition | `Edm.String` | No | 26 |
| WithholdingTaxCode | `Edm.String` | No | 2 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrder | `PurchaseOrder_Type` | No |
| _PurchaseOrderItem | `PurchaseOrderItem_Type` | No |

---

## Entity: `PurchaseOrderAccountAssignment_Type`
- **Primary Key**: `PurchaseOrder, PurchaseOrderItem, AccountAssignmentNumber`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| AccountAssignmentNumber | `Edm.String` | No | 2 |
| AcctLineFinalReason | `Edm.String` | No | 2 |
| BudgetPeriod | `Edm.String` | No | 10 |
| BusinessArea | `Edm.String` | No | 4 |
| BusinessProcess | `Edm.String` | No | 12 |
| ChartOfAccounts | `Edm.String` | No | 4 |
| CommitmentItemShortID | `Edm.String` | No | 14 |
| CompanyCode | `Edm.String` | No | 4 |
| ControllingArea | `Edm.String` | No | 4 |
| CostCenter | `Edm.String` | No | 10 |
| CostCtrActivityType | `Edm.String` | No | 6 |
| CostObject | `Edm.String` | No | 12 |
| CreationDate | `Edm.Date` | Yes | - |
| DocumentCurrency | `Edm.String` | No | 3 |
| EarmarkedFundsDocument | `Edm.String` | No | 10 |
| EarmarkedFundsDocumentItem | `Edm.String` | No | 3 |
| FixedAsset | `Edm.String` | No | 4 |
| FunctionalArea | `Edm.String` | No | 16 |
| Fund | `Edm.String` | No | 10 |
| FundsCenter | `Edm.String` | No | 16 |
| GLAccount | `Edm.String` | No | 10 |
| GoodsRecipientName | `Edm.String` | No | 12 |
| GrantID | `Edm.String` | No | 20 |
| IsAcctLineFinal | `Edm.Boolean` | No | - |
| IsDeleted | `Edm.Boolean` | No | - |
| IsFinallyInvoiced | `Edm.Boolean` | No | - |
| JointVentureRecoveryCode | `Edm.String` | No | 2 |
| MasterFixedAsset | `Edm.String` | No | 12 |
| MultipleAcctAssgmtDistrPercent | `Edm.Decimal` | No | - |
| NetworkActivity | `Edm.String` | No | 4 |
| NetworkActivityInternalID | `Edm.String` | No | 8 |
| NonDeductibleInputTaxAmount | `Edm.Decimal` | No | - |
| OrderID | `Edm.String` | No | 12 |
| OrderIntBillOfOperationsItem | `Edm.String` | No | 8 |
| OrderInternalID | `Edm.String` | No | 10 |
| OrderQuantityUnit | `Edm.String` | No | 3 |
| PartnerAccountNumber | `Edm.String` | No | 10 |
| ProfitCenter | `Edm.String` | No | 10 |
| ProjectNetwork | `Edm.String` | No | 12 |
| ProjectNetworkInternalID | `Edm.String` | No | 10 |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchaseOrderItem | `Edm.String` | No | 5 |
| PurgDocNetAmount | `Edm.Decimal` | No | - |
| Quantity | `Edm.Decimal` | No | - |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_purchaseorder_2.v0001.SAP__Message)` | No | - |
| SalesOrder | `Edm.String` | No | 10 |
| SalesOrderItem | `Edm.String` | No | 6 |
| SalesOrderScheduleLine | `Edm.String` | No | 4 |
| ServiceDocument | `Edm.String` | No | 10 |
| ServiceDocumentItem | `Edm.String` | No | 6 |
| ServiceDocumentType | `Edm.String` | No | 4 |
| SettlementReferenceDate | `Edm.Date` | Yes | - |
| TaxCode | `Edm.String` | No | 2 |
| TaxJurisdiction | `Edm.String` | No | 15 |
| UnloadingPointName | `Edm.String` | No | 25 |
| ValidityDate | `Edm.Date` | Yes | - |
| WBSElementExternalID | `Edm.String` | No | 24 |
| WBSElementInternalID | `Edm.String` | No | 8 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrder | `PurchaseOrder_Type` | No |
| _PurchaseOrderItem | `PurchaseOrderItem_Type` | No |

---

## Entity: `PurchaseOrderInvoicingPlan_Type`
- **Primary Key**: `PurchaseOrder, PurchaseOrderItem, InvoicingPlan`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| InvoicingPlan | `Edm.String` | No | 10 |
| InvoicingPlanEndDate | `Edm.Date` | Yes | - |
| InvoicingPlanNextInvcDateRule | `Edm.String` | No | 2 |
| InvoicingPlanStartDate | `Edm.Date` | Yes | - |
| InvoicingPlanType | `Edm.String` | No | 2 |
| Plant | `Edm.String` | No | 4 |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchaseOrderItem | `Edm.String` | No | 5 |
| PurchaseOrderType | `Edm.String` | No | 4 |
| PurchasingGroup | `Edm.String` | No | 3 |
| PurchasingOrganization | `Edm.String` | No | 4 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_purchaseorder_2.v0001.SAP__Message)` | No | - |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _POInvoicingPlanItem | `POInvoicingPlanItem_Type` | Yes |
| _PurchaseOrder | `PurchaseOrder_Type` | No |
| _PurchaseOrderItem | `PurchaseOrderItem_Type` | No |

---

## Entity: `PurchaseOrderItemNote_Type`
- **Primary Key**: `PurchaseOrder, PurchaseOrderItem, TextObjectType, Language`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| Language | `Edm.String` | No | 2 |
| PlainLongText | `Edm.String` | No | - |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchaseOrderItem | `Edm.String` | No | 5 |
| PurchaseOrderItemUniqueID | `Edm.String` | No | 15 |
| TextObjectType | `Edm.String` | No | 4 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrder | `PurchaseOrder_Type` | No |
| _PurchaseOrderItem | `PurchaseOrderItem_Type` | No |

---

## Entity: `PurchaseOrderItem_Type`
- **Primary Key**: `PurchaseOrder, PurchaseOrderItem`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| AccountAssignmentCategory | `Edm.String` | No | 1 |
| AllocationTable | `Edm.String` | No | 10 |
| AllocationTableItem | `Edm.String` | No | 5 |
| ArticleCategory | `Edm.String` | No | 2 |
| BR_CFOPCategory | `Edm.String` | No | 2 |
| BR_IsProducedInHouse | `Edm.Boolean` | No | - |
| BR_MaterialOrigin | `Edm.String` | No | 1 |
| BR_MaterialUsage | `Edm.String` | No | 1 |
| BR_NCM | `Edm.String` | No | 16 |
| BaseUnit | `Edm.String` | No | 3 |
| Batch | `Edm.String` | No | 10 |
| CommodityCode | `Edm.String` | No | 30 |
| CompanyCode | `Edm.String` | No | 4 |
| ConsumptionPosting | `Edm.String` | No | 1 |
| ConsumptionTaxCtrlCode | `Edm.String` | No | 16 |
| CrossPlantConfigurableProduct | `Edm.String` | No | 18 |
| Customer | `Edm.String` | No | 10 |
| DeliveryDocumentType | `Edm.String` | No | 4 |
| DiscountInKindEligibility | `Edm.String` | No | 1 |
| DiversionStatus | `Edm.String` | No | 1 |
| DocumentCurrency | `Edm.String` | No | 3 |
| DownPaymentAmount | `Edm.Decimal` | No | - |
| DownPaymentDueDate | `Edm.Date` | Yes | - |
| DownPaymentPercentageOfTotAmt | `Edm.Decimal` | No | - |
| DownPaymentType | `Edm.String` | No | 4 |
| EffectiveAmount | `Edm.Decimal` | No | - |
| EvaldRcptSettlmtIsAllowed | `Edm.Boolean` | No | - |
| ExpectedOverallLimitAmount | `Edm.Decimal` | No | - |
| GoodsReceiptDurationInDays | `Edm.Decimal` | No | - |
| GoodsReceiptIsExpected | `Edm.Boolean` | No | - |
| GoodsReceiptIsNonValuated | `Edm.Boolean` | No | - |
| GoodsReceiptLatestCreationDate | `Edm.Date` | Yes | - |
| GrossAmount | `Edm.Decimal` | No | - |
| IncotermsClassification | `Edm.String` | No | 3 |
| IncotermsLocation1 | `Edm.String` | No | 70 |
| IncotermsLocation2 | `Edm.String` | No | 70 |
| IncotermsTransferLocation | `Edm.String` | No | 28 |
| InternationalArticleNumber | `Edm.String` | No | 18 |
| IntrastatServiceCode | `Edm.String` | No | 30 |
| InventorySpecialStockType | `Edm.String` | No | 1 |
| InvoiceIsExpected | `Edm.Boolean` | No | - |
| InvoiceIsGoodsReceiptBased | `Edm.Boolean` | No | - |
| IsCompletelyDelivered | `Edm.Boolean` | No | - |
| IsFinallyInvoiced | `Edm.Boolean` | No | - |
| IsOrderAcknRqd | `Edm.Boolean` | No | - |
| IsReturnsItem | `Edm.Boolean` | No | - |
| IsStatisticalItem | `Edm.Boolean` | No | - |
| IssuingStorageLocation | `Edm.String` | No | 4 |
| ItemGrossWeight | `Edm.Decimal` | No | - |
| ItemHasValueAddedService | `Edm.Boolean` | No | - |
| ItemIsRejectedBySupplier | `Edm.Boolean` | No | - |
| ItemNetWeight | `Edm.Decimal` | No | - |
| ItemVolume | `Edm.Decimal` | No | - |
| ItemVolumeUnit | `Edm.String` | No | 3 |
| ItemWeightUnit | `Edm.String` | No | 3 |
| ManualDeliveryAddressID | `Edm.String` | No | 10 |
| Manufacturer | `Edm.String` | No | 10 |
| ManufacturerMaterial | `Edm.String` | No | 18 |
| ManufacturerPartNmbr | `Edm.String` | No | 40 |
| Material | `Edm.String` | No | 18 |
| MaterialFreightGroup | `Edm.String` | No | 8 |
| MaterialGroup | `Edm.String` | No | 9 |
| MaterialType | `Edm.String` | No | 4 |
| MultipleAcctAssgmtDistribution | `Edm.String` | No | 1 |
| NetAmount | `Edm.Decimal` | No | - |
| NetPriceAmount | `Edm.Decimal` | No | - |
| NetPriceQuantity | `Edm.Decimal` | No | - |
| NonDeductibleInputTaxAmount | `Edm.Decimal` | No | - |
| OrdPriceUnitToOrderUnitDnmntr | `Edm.Decimal` | No | - |
| OrderItemQtyToBaseQtyDnmntr | `Edm.Decimal` | No | - |
| OrderItemQtyToBaseQtyNmrtr | `Edm.Decimal` | No | - |
| OrderPriceUnit | `Edm.String` | No | 3 |
| OrderPriceUnitToOrderUnitNmrtr | `Edm.Decimal` | No | - |
| OrderQuantity | `Edm.Decimal` | No | - |
| OverallLimitAmount | `Edm.Decimal` | No | - |
| OverdelivTolrtdLmtRatioInPct | `Edm.Decimal` | No | - |
| PartialDeliveryIsAllowed | `Edm.String` | No | 1 |
| PartialInvoiceDistribution | `Edm.String` | No | 1 |
| PlannedDeliveryDurationInDays | `Edm.Decimal` | No | - |
| Plant | `Edm.String` | No | 4 |
| PlndOrderReplnmtElmntType | `Edm.String` | No | 1 |
| PriceIsToBePrinted | `Edm.Boolean` | No | - |
| PricingDateControl | `Edm.String` | No | 1 |
| PriorSupplier | `Edm.String` | No | 10 |
| ProductCharacteristic1 | `Edm.String` | No | 18 |
| ProductCharacteristic2 | `Edm.String` | No | 18 |
| ProductCharacteristic3 | `Edm.String` | No | 18 |
| ProductCollection | `Edm.String` | No | 10 |
| ProductPurchasePointsQty | `Edm.Decimal` | No | - |
| ProductPurchasePointsQtyUnit | `Edm.String` | No | 3 |
| ProductSeason | `Edm.String` | No | 10 |
| ProductSeasonYear | `Edm.String` | No | 4 |
| ProductTheme | `Edm.String` | No | 10 |
| ProductTypeCode | `Edm.String` | No | 2 |
| ProfitCenter | `Edm.String` | No | 10 |
| PurContractForOverallLimit | `Edm.String` | No | 10 |
| PurContractItemForOverallLimit | `Edm.String` | No | 5 |
| PurchaseContract | `Edm.String` | No | 10 |
| PurchaseContractItem | `Edm.String` | No | 5 |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchaseOrderCategory | `Edm.String` | No | 1 |
| PurchaseOrderItem | `Edm.String` | No | 5 |
| PurchaseOrderItemCategory | `Edm.String` | No | 1 |
| PurchaseOrderItemText | `Edm.String` | No | 40 |
| PurchaseOrderQuantityUnit | `Edm.String` | No | 3 |
| PurchaseOrderReferenceType | `Edm.String` | No | 1 |
| PurchaseRequisition | `Edm.String` | No | 10 |
| PurchaseRequisitionItem | `Edm.String` | No | 5 |
| PurchasingDocumentDeletionCode | `Edm.String` | No | 1 |
| PurchasingInfoRecord | `Edm.String` | No | 10 |
| PurchasingInfoRecordUpdateCode | `Edm.String` | No | 1 |
| PurchasingItemIsFreeOfCharge | `Edm.Boolean` | No | - |
| PurchasingOrderReason | `Edm.String` | No | 3 |
| PurchasingParentItem | `Edm.String` | No | 5 |
| PurgConfigurableItemNumber | `Edm.String` | No | 40 |
| PurgDocAggrgdSubitemCategory | `Edm.String` | No | 1 |
| PurgDocOrderAcknNumber | `Edm.String` | No | 20 |
| PurgDocPriceDate | `Edm.Date` | Yes | - |
| PurgDocSubitemCategory | `Edm.String` | No | 1 |
| PurgExternalSortNumber | `Edm.String` | No | 5 |
| PurgItemIsBlockedForDelivery | `Edm.Boolean` | No | - |
| PurgProdCmplncDngrsGoodsStatus | `Edm.String` | No | 1 |
| PurgProdCmplncSupplierStatus | `Edm.String` | No | 1 |
| PurgProductMarketabilityStatus | `Edm.String` | No | 1 |
| PurgSafetyDataSheetStatus | `Edm.String` | No | 1 |
| ReferenceDeliveryAddressID | `Edm.String` | No | 10 |
| ReferenceDocumentItem | `Edm.String` | No | 6 |
| ReferenceDocumentNumber | `Edm.String` | No | 10 |
| RequirementTracking | `Edm.String` | No | 10 |
| RequisitionerName | `Edm.String` | No | 12 |
| RetailPromotion | `Edm.String` | No | 10 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_purchaseorder_2.v0001.SAP__Message)` | No | - |
| SeasonCompletenessStatus | `Edm.String` | No | 1 |
| ServicePackage | `Edm.String` | No | 10 |
| ServicePerformer | `Edm.String` | No | 10 |
| ShippingGroupNumber | `Edm.String` | No | 10 |
| ShippingGroupRule | `Edm.String` | No | 4 |
| ShippingInstruction | `Edm.String` | No | 2 |
| StockSegment | `Edm.String` | No | 40 |
| StockType | `Edm.String` | No | 1 |
| StorageLocation | `Edm.String` | No | 4 |
| Subcontractor | `Edm.String` | No | 10 |
| Subtotal1Amount | `Edm.Decimal` | No | - |
| Subtotal2Amount | `Edm.Decimal` | No | - |
| Subtotal3Amount | `Edm.Decimal` | No | - |
| Subtotal4Amount | `Edm.Decimal` | No | - |
| Subtotal5Amount | `Edm.Decimal` | No | - |
| Subtotal6Amount | `Edm.Decimal` | No | - |
| SupplierConfirmationControlKey | `Edm.String` | No | 4 |
| SupplierIsSubcontractor | `Edm.Boolean` | No | - |
| SupplierMaterialNumber | `Edm.String` | No | 35 |
| SupplierQuotation | `Edm.String` | No | 10 |
| SupplierQuotationItem | `Edm.String` | No | 5 |
| SupplierSubrange | `Edm.String` | No | 6 |
| TaxCode | `Edm.String` | No | 2 |
| TaxCountry | `Edm.String` | No | 3 |
| TaxDeterminationDate | `Edm.Date` | Yes | - |
| TaxJurisdiction | `Edm.String` | No | 15 |
| UnderdelivTolrtdLmtRatioInPct | `Edm.Decimal` | No | - |
| UnlimitedOverdeliveryIsAllowed | `Edm.Boolean` | No | - |
| ValAddedSrvcParentItmNumber | `Edm.String` | No | 5 |
| ValuationCategory | `Edm.String` | No | 1 |
| ValuationType | `Edm.String` | No | 10 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _DeliveryAddress | `PurOrderItemDeliveryAddress_Type` | No |
| _PurOrdAccountAssignment | `PurchaseOrderAccountAssignment_Type` | Yes |
| _PurOrdPricingElement | `PurOrderItemPricingElement_Type` | Yes |
| _PurchaseOrder | `PurchaseOrder_Type` | No |
| _PurchaseOrderInvoicingPlan | `PurchaseOrderInvoicingPlan_Type` | Yes |
| _PurchaseOrderItemNote | `PurchaseOrderItemNote_Type` | Yes |
| _PurchaseOrderScheduleLineTP | `PurchaseOrderScheduleLine_Type` | Yes |

---

## Entity: `PurchaseOrderNote_Type`
- **Primary Key**: `PurchaseOrder, TextObjectType, Language`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| Language | `Edm.String` | No | 2 |
| PlainLongText | `Edm.String` | No | - |
| PurchaseOrder | `Edm.String` | No | 10 |
| TextObjectType | `Edm.String` | No | 4 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrder | `PurchaseOrder_Type` | No |

---

## Entity: `PurchaseOrderPartner_Type`
- **Primary Key**: `PurchaseOrder, PartnerFunction`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| CreatedByUser | `Edm.String` | No | 12 |
| CreationDate | `Edm.Date` | Yes | - |
| DefaultPartner | `Edm.Boolean` | No | - |
| EmploymentInternalID | `Edm.String` | No | 8 |
| PartnerCounter | `Edm.String` | No | 3 |
| PartnerFunction | `Edm.String` | No | 2 |
| PersonWorkAgreement | `Edm.String` | No | 8 |
| Plant | `Edm.String` | No | 4 |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchasingDocumentPartnerType | `Edm.String` | No | 2 |
| PurchasingOrganization | `Edm.String` | No | 4 |
| Supplier | `Edm.String` | No | 10 |
| SupplierContact | `Edm.String` | No | 10 |
| SupplierHierarchyCategory | `Edm.String` | No | 1 |
| SupplierSubrange | `Edm.String` | No | 6 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrderTP | `PurchaseOrder_Type` | No |

---

## Entity: `PurchaseOrderScheduleLine_Type`
- **Primary Key**: `PurchaseOrder, PurchaseOrderItem, ScheduleLine`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| Batch | `Edm.String` | No | 10 |
| BatchBySupplier | `Edm.String` | No | 15 |
| Currency | `Edm.String` | No | 3 |
| DelivDateCategory | `Edm.String` | No | 1 |
| GoodsIssueDate | `Edm.Date` | Yes | - |
| GoodsIssueTime | `Edm.TimeOfDay` | No | - |
| LoadingDate | `Edm.Date` | Yes | - |
| LoadingTime | `Edm.TimeOfDay` | No | - |
| OpenPurchaseOrderQuantity | `Edm.Decimal` | No | - |
| PerformancePeriodEndDate | `Edm.Date` | Yes | - |
| PerformancePeriodStartDate | `Edm.Date` | Yes | - |
| ProductAvailabilityDate | `Edm.Date` | Yes | - |
| ProductAvailabilityTime | `Edm.TimeOfDay` | No | - |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchaseOrderItem | `Edm.String` | No | 5 |
| PurchaseOrderQuantityUnit | `Edm.String` | No | 3 |
| PurchaseRequisition | `Edm.String` | No | 10 |
| PurchaseRequisitionItem | `Edm.String` | No | 5 |
| RouteSchedule | `Edm.String` | No | 10 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_purchaseorder_2.v0001.SAP__Message)` | No | - |
| SchedLineStscDeliveryDate | `Edm.Date` | Yes | - |
| ScheduleLine | `Edm.String` | No | 4 |
| ScheduleLineDeliveryDate | `Edm.Date` | Yes | - |
| ScheduleLineDeliveryTime | `Edm.TimeOfDay` | No | - |
| ScheduleLineOrderDate | `Edm.Date` | Yes | - |
| ScheduleLineOrderQuantity | `Edm.Decimal` | No | - |
| TransportationPlanningDate | `Edm.Date` | Yes | - |
| TransportationPlanningTime | `Edm.TimeOfDay` | No | - |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrder | `PurchaseOrder_Type` | No |
| _PurchaseOrderItem | `PurchaseOrderItem_Type` | No |
| _SubcontractingComponent | `POSubcontractingComponent_Type` | Yes |

---

## Entity: `PurchaseOrderSupplierAddress_Type`
- **Primary Key**: `SupplierAddressID, PurchaseOrder`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| AddressID | `Edm.String` | No | 10 |
| AddressPersonID | `Edm.String` | No | 10 |
| AddressRepresentationCode | `Edm.String` | No | 1 |
| AddressSearchTerm1 | `Edm.String` | No | 20 |
| AddressSearchTerm2 | `Edm.String` | No | 20 |
| AddressTimeZone | `Edm.String` | No | 6 |
| AddresseeFullName | `Edm.String` | No | 80 |
| Building | `Edm.String` | No | 20 |
| CareOfName | `Edm.String` | No | 40 |
| CityName | `Edm.String` | No | 40 |
| CompanyPostalCode | `Edm.String` | No | 10 |
| CorrespondenceLanguage | `Edm.String` | No | 2 |
| Country | `Edm.String` | No | 3 |
| DeliveryServiceNumber | `Edm.String` | No | 10 |
| DeliveryServiceTypeCode | `Edm.String` | No | 4 |
| DistrictName | `Edm.String` | No | 40 |
| EmailAddress | `Edm.String` | No | 241 |
| Floor | `Edm.String` | No | 10 |
| FormOfAddress | `Edm.String` | No | 4 |
| HouseNumber | `Edm.String` | No | 10 |
| HouseNumberSupplementText | `Edm.String` | No | 10 |
| OrganizationName1 | `Edm.String` | No | 40 |
| OrganizationName2 | `Edm.String` | No | 40 |
| OrganizationName3 | `Edm.String` | No | 40 |
| OrganizationName4 | `Edm.String` | No | 40 |
| POBox | `Edm.String` | No | 10 |
| POBoxDeviatingCityName | `Edm.String` | No | 40 |
| POBoxDeviatingCountry | `Edm.String` | No | 3 |
| POBoxDeviatingRegion | `Edm.String` | No | 3 |
| POBoxIsWithoutNumber | `Edm.Boolean` | No | - |
| POBoxLobbyName | `Edm.String` | No | 40 |
| POBoxPostalCode | `Edm.String` | No | 10 |
| PostalCode | `Edm.String` | No | 10 |
| PrfrdCommMediumType | `Edm.String` | No | 3 |
| PurchaseOrder | `Edm.String` | No | 10 |
| Region | `Edm.String` | No | 3 |
| RegionalStructureCheckStatus | `Edm.String` | No | 1 |
| RoomNumber | `Edm.String` | No | 10 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_purchaseorder_2.v0001.SAP__Message)` | No | - |
| StreetName | `Edm.String` | No | 60 |
| StreetPrefixName1 | `Edm.String` | No | 40 |
| StreetPrefixName2 | `Edm.String` | No | 40 |
| StreetSuffixName1 | `Edm.String` | No | 40 |
| StreetSuffixName2 | `Edm.String` | No | 40 |
| SupplierAddressID | `Edm.String` | No | 10 |
| TaxJurisdiction | `Edm.String` | No | 15 |
| TransportZone | `Edm.String` | No | 10 |
| VillageName | `Edm.String` | No | 40 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrderTP | `PurchaseOrder_Type` | No |

---

## Entity: `PurchaseOrder_Type`
- **Primary Key**: `PurchaseOrder`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| CashDiscount1Days | `Edm.Decimal` | No | - |
| CashDiscount1Percent | `Edm.Decimal` | No | - |
| CashDiscount2Days | `Edm.Decimal` | No | - |
| CashDiscount2Percent | `Edm.Decimal` | No | - |
| CompanyCode | `Edm.String` | No | 4 |
| CorrespncExternalReference | `Edm.String` | No | 12 |
| CorrespncInternalReference | `Edm.String` | No | 12 |
| CreatedByUser | `Edm.String` | No | 12 |
| CreationDate | `Edm.Date` | Yes | - |
| Customer | `Edm.String` | No | 10 |
| DocumentCurrency | `Edm.String` | No | 3 |
| DownPaymentAmount | `Edm.Decimal` | No | - |
| DownPaymentDueDate | `Edm.Date` | Yes | - |
| DownPaymentPercentageOfTotAmt | `Edm.Decimal` | No | - |
| DownPaymentType | `Edm.String` | No | 4 |
| ExchangeRate | `Edm.Decimal` | No | - |
| ExchangeRateIsFixed | `Edm.Boolean` | No | - |
| IncotermsClassification | `Edm.String` | No | 3 |
| IncotermsLocation1 | `Edm.String` | No | 70 |
| IncotermsLocation2 | `Edm.String` | No | 70 |
| IncotermsTransferLocation | `Edm.String` | No | 28 |
| IncotermsVersion | `Edm.String` | No | 4 |
| InvoicingParty | `Edm.String` | No | 10 |
| IsIntrastatReportingExcluded | `Edm.Boolean` | No | - |
| IsIntrastatReportingRelevant | `Edm.Boolean` | No | - |
| ItemNumberIntervalForSubItems | `Edm.String` | No | 5 |
| Language | `Edm.String` | No | 2 |
| LastChangeDateTime | `Edm.DateTimeOffset` | Yes | - |
| ManualSupplierAddressID | `Edm.String` | No | 10 |
| NetPaymentDays | `Edm.Decimal` | No | - |
| PaymentTerms | `Edm.String` | No | 4 |
| PricingDocument | `Edm.String` | No | 10 |
| PricingProcedure | `Edm.String` | No | 6 |
| PurchaseContract | `Edm.String` | No | 10 |
| PurchaseOrder | `Edm.String` | No | 10 |
| PurchaseOrderDate | `Edm.Date` | Yes | - |
| PurchaseOrderDeletionCode | `Edm.String` | No | 1 |
| PurchaseOrderSubtype | `Edm.String` | No | 1 |
| PurchaseOrderType | `Edm.String` | No | 4 |
| PurchasingCompletenessStatus | `Edm.Boolean` | No | - |
| PurchasingDocumentOrigin | `Edm.String` | No | 1 |
| PurchasingDocumentProcessCode | `Edm.String` | No | 3 |
| PurchasingGroup | `Edm.String` | No | 3 |
| PurchasingOrganization | `Edm.String` | No | 4 |
| PurchasingProcessingStatus | `Edm.String` | No | 2 |
| PurchasingReleaseStrategy | `Edm.String` | No | 2 |
| PurgAggrgdProdCmplncSuplrSts | `Edm.String` | No | 1 |
| PurgAggrgdProdMarketabilitySts | `Edm.String` | No | 1 |
| PurgAggrgdSftyDataSheetStatus | `Edm.String` | No | 1 |
| PurgProdCmplncTotDngrsGoodsSts | `Edm.String` | No | 1 |
| PurgReasonForDocCancellation | `Edm.String` | No | 2 |
| PurgReleaseSequenceStatus | `Edm.String` | No | 8 |
| QuotationSubmissionDate | `Edm.Date` | Yes | - |
| ReleaseCode | `Edm.String` | No | 1 |
| ReleaseIsNotCompleted | `Edm.Boolean` | No | - |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_purchaseorder_2.v0001.SAP__Message)` | No | - |
| Supplier | `Edm.String` | No | 10 |
| SupplierAddressID | `Edm.String` | No | 10 |
| SupplierPhoneNumber | `Edm.String` | No | 16 |
| SupplierQuotationExternalID | `Edm.String` | No | 10 |
| SupplierRespSalesPersonName | `Edm.String` | No | 30 |
| SupplyingPlant | `Edm.String` | No | 4 |
| SupplyingSupplier | `Edm.String` | No | 10 |
| TaxReturnCountry | `Edm.String` | No | 3 |
| VATRegistrationCountry | `Edm.String` | No | 3 |
| ValidityEndDate | `Edm.Date` | Yes | - |
| ValidityStartDate | `Edm.Date` | Yes | - |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _PurchaseOrderItem | `PurchaseOrderItem_Type` | Yes |
| _PurchaseOrderNote | `PurchaseOrderNote_Type` | Yes |
| _PurchaseOrderPartner | `PurchaseOrderPartner_Type` | Yes |
| _SupplierAddress | `PurchaseOrderSupplierAddress_Type` | No |

---

## Entity: `SalesOrderItemPartner_Type`
- **Primary Key**: `SalesOrder, SalesOrderItem, PartnerFunction`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| ContactPerson | `Edm.String` | No | 10 |
| Customer | `Edm.String` | No | 10 |
| PartnerFunction | `Edm.String` | No | 2 |
| Personnel | `Edm.String` | No | 8 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_salesorder.v0001.SAP__Message)` | No | - |
| SalesOrder | `Edm.String` | No | 10 |
| SalesOrderItem | `Edm.String` | No | 6 |
| Supplier | `Edm.String` | No | 10 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _Item | `SalesOrderItem_Type` | No |
| _SalesOrder | `SalesOrder_Type` | No |

---

## Entity: `SalesOrderItemPricingElmnt_Type`
- **Primary Key**: `SalesOrder, SalesOrderItem, PricingProcedureStep, PricingProcedureCounter`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| ConditionAmount | `Edm.Decimal` | No | - |
| ConditionAmountIsNull | `Edm.Boolean` | No | - |
| ConditionBaseAmount | `Edm.Decimal` | No | - |
| ConditionBaseQuantity | `Edm.Decimal` | No | - |
| ConditionBaseValueIsAmount | `Edm.Boolean` | No | - |
| ConditionBaseValueIsQuantity | `Edm.Boolean` | No | - |
| ConditionCalculationType | `Edm.String` | No | 3 |
| ConditionCurrency | `Edm.String` | No | 3 |
| ConditionQuantity | `Edm.Decimal` | No | - |
| ConditionQuantityISOUnit | `Edm.String` | No | 3 |
| ConditionQuantityIsNull | `Edm.Boolean` | No | - |
| ConditionQuantitySAPUnit | `Edm.String` | No | 3 |
| ConditionRateAmount | `Edm.Decimal` | No | - |
| ConditionRateRatio | `Edm.Decimal` | No | - |
| ConditionRateRatioISOUnit | `Edm.String` | No | 3 |
| ConditionRateRatioSAPUnit | `Edm.String` | No | 3 |
| ConditionRateValueIsAmount | `Edm.Boolean` | No | - |
| ConditionRateValueIsNull | `Edm.Boolean` | No | - |
| ConditionRateValueIsRatio | `Edm.Boolean` | No | - |
| ConditionType | `Edm.String` | No | 4 |
| PricingProcedureCounter | `Edm.String` | No | 3 |
| PricingProcedureStep | `Edm.String` | No | 3 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_salesorder.v0001.SAP__Message)` | No | - |
| SalesOrder | `Edm.String` | No | 10 |
| SalesOrderItem | `Edm.String` | No | 6 |
| TransactionCurrency | `Edm.String` | No | 3 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _Item | `SalesOrderItem_Type` | No |
| _SalesOrder | `SalesOrder_Type` | No |

---

## Entity: `SalesOrderItem_Type`
- **Primary Key**: `SalesOrder, SalesOrderItem`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| Batch | `Edm.String` | No | 10 |
| BillingBlockStatus | `Edm.String` | No | 1 |
| BillingDocumentDate | `Edm.Date` | Yes | - |
| BusinessArea | `Edm.String` | No | 4 |
| ChmlCmplncStatus | `Edm.String` | No | 1 |
| ConfdDelivQtyInOrderQtyUnit | `Edm.Decimal` | No | - |
| ConfirmedDeliveryDate | `Edm.Date` | Yes | - |
| ControllingArea | `Edm.String` | No | 4 |
| CustomerGroup | `Edm.String` | No | 2 |
| CustomerPaymentTerms | `Edm.String` | No | 4 |
| CustomerPriceGroup | `Edm.String` | No | 2 |
| DangerousGoodsStatus | `Edm.String` | No | 1 |
| DeliveryBlockStatus | `Edm.String` | No | 1 |
| DeliveryDateTypeRule | `Edm.String` | No | 1 |
| DeliveryGroup | `Edm.String` | No | 3 |
| DeliveryPriority | `Edm.String` | No | 2 |
| DeliveryStatus | `Edm.String` | No | 1 |
| FixedValueDate | `Edm.Date` | Yes | - |
| HigherLevelItem | `Edm.String` | No | 6 |
| HigherLevelItemCategory | `Edm.String` | No | 4 |
| IncotermsClassification | `Edm.String` | No | 3 |
| IncotermsLocation1 | `Edm.String` | No | 70 |
| IncotermsLocation2 | `Edm.String` | No | 70 |
| IncotermsVersion | `Edm.String` | No | 4 |
| InternationalArticleNumber | `Edm.String` | No | 18 |
| ItemBillingBlockReason | `Edm.String` | No | 2 |
| ItemCategoryGroup | `Edm.String` | No | 4 |
| ItemGeneralIncompletionStatus | `Edm.String` | No | 1 |
| ItemGrossWeight | `Edm.Decimal` | No | - |
| ItemNetWeight | `Edm.Decimal` | No | - |
| ItemVolume | `Edm.Decimal` | No | - |
| ItemVolumeISOUnit | `Edm.String` | No | 3 |
| ItemVolumeSAPUnit | `Edm.String` | No | 3 |
| ItemWeightISOUnit | `Edm.String` | No | 3 |
| ItemWeightSAPUnit | `Edm.String` | No | 3 |
| MaterialByCustomer | `Edm.String` | No | 35 |
| MaterialPricingGroup | `Edm.String` | No | 2 |
| MatlAccountAssignmentGroup | `Edm.String` | No | 2 |
| MaxNmbrOfPartialDelivery | `Edm.Decimal` | No | - |
| NetAmount | `Edm.Decimal` | No | - |
| OrderQuantityISOUnit | `Edm.String` | No | 3 |
| OrderQuantitySAPUnit | `Edm.String` | No | 3 |
| OrderRelatedBillingStatus | `Edm.String` | No | 1 |
| OvrlTrdCmplncLegalCtrlChkSts | `Edm.String` | No | 1 |
| PartialDeliveryIsAllowed | `Edm.String` | No | 1 |
| Plant | `Edm.String` | No | 4 |
| PricingDate | `Edm.Date` | Yes | - |
| Product | `Edm.String` | No | 18 |
| ProductConfiguration | `Edm.String` | No | 18 |
| ProductGroup | `Edm.String` | No | 9 |
| ProfitCenter | `Edm.String` | No | 10 |
| PurchaseOrderByCustomer | `Edm.String` | No | 35 |
| ReceivingPoint | `Edm.String` | No | 25 |
| RequestedDeliveryDate | `Edm.Date` | Yes | - |
| RequestedQuantity | `Edm.Decimal` | No | - |
| RequestedQuantityISOUnit | `Edm.String` | No | 3 |
| RequestedQuantitySAPUnit | `Edm.String` | No | 3 |
| Route | `Edm.String` | No | 6 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_salesorder.v0001.SAP__Message)` | No | - |
| SDDocumentItemUsage | `Edm.String` | No | 4 |
| SDDocumentRejectionStatus | `Edm.String` | No | 1 |
| SDPricingProcedure | `Edm.String` | No | 6 |
| SDProcessStatus | `Edm.String` | No | 1 |
| SafetyDataSheetStatus | `Edm.String` | No | 1 |
| SalesDocumentRjcnReason | `Edm.String` | No | 2 |
| SalesOrder | `Edm.String` | No | 10 |
| SalesOrderItem | `Edm.String` | No | 6 |
| SalesOrderItemCategory | `Edm.String` | No | 4 |
| SalesOrderItemText | `Edm.String` | No | 40 |
| ServicesRenderedDate | `Edm.Date` | Yes | - |
| ShippingPoint | `Edm.String` | No | 4 |
| ShippingType | `Edm.String` | No | 2 |
| SlsOrderItemDownPaymentStatus | `Edm.String` | No | 1 |
| StorageLocation | `Edm.String` | No | 4 |
| TaxAmount | `Edm.Decimal` | No | - |
| TransactionCurrency | `Edm.String` | No | 3 |
| TrdCmplncEmbargoSts | `Edm.String` | No | 1 |
| TrdCmplncSnctndListChkSts | `Edm.String` | No | 1 |
| WBSElementExternalID | `Edm.String` | No | 24 |
| WBSElementInternalID | `Edm.String` | No | 8 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _ItemPartner | `SalesOrderItemPartner_Type` | Yes |
| _ItemPricingElement | `SalesOrderItemPricingElmnt_Type` | Yes |
| _SalesOrder | `SalesOrder_Type` | No |

---

## Entity: `SalesOrderPartner_Type`
- **Primary Key**: `SalesOrder, PartnerFunction`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| ContactPerson | `Edm.String` | No | 10 |
| Customer | `Edm.String` | No | 10 |
| PartnerFunction | `Edm.String` | No | 2 |
| Personnel | `Edm.String` | No | 8 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_salesorder.v0001.SAP__Message)` | No | - |
| SalesOrder | `Edm.String` | No | 10 |
| Supplier | `Edm.String` | No | 10 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _SalesOrder | `SalesOrder_Type` | No |

---

## Entity: `SalesOrderPricingElement_Type`
- **Primary Key**: `SalesOrder, PricingProcedureStep, PricingProcedureCounter`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| ConditionAmount | `Edm.Decimal` | No | - |
| ConditionAmountIsNull | `Edm.Boolean` | No | - |
| ConditionBaseAmount | `Edm.Decimal` | No | - |
| ConditionBaseQuantity | `Edm.Decimal` | No | - |
| ConditionBaseValueIsAmount | `Edm.Boolean` | No | - |
| ConditionBaseValueIsQuantity | `Edm.Boolean` | No | - |
| ConditionCalculationType | `Edm.String` | No | 3 |
| ConditionCurrency | `Edm.String` | No | 3 |
| ConditionQuantity | `Edm.Decimal` | No | - |
| ConditionQuantityISOUnit | `Edm.String` | No | 3 |
| ConditionQuantityIsNull | `Edm.Boolean` | No | - |
| ConditionQuantitySAPUnit | `Edm.String` | No | 3 |
| ConditionRateAmount | `Edm.Decimal` | No | - |
| ConditionRateRatio | `Edm.Decimal` | No | - |
| ConditionRateRatioISOUnit | `Edm.String` | No | 3 |
| ConditionRateRatioSAPUnit | `Edm.String` | No | 3 |
| ConditionRateValueIsAmount | `Edm.Boolean` | No | - |
| ConditionRateValueIsNull | `Edm.Boolean` | No | - |
| ConditionRateValueIsRatio | `Edm.Boolean` | No | - |
| ConditionType | `Edm.String` | No | 4 |
| PricingProcedureCounter | `Edm.String` | No | 3 |
| PricingProcedureStep | `Edm.String` | No | 3 |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_salesorder.v0001.SAP__Message)` | No | - |
| SalesOrder | `Edm.String` | No | 10 |
| TransactionCurrency | `Edm.String` | No | 3 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _SalesOrder | `SalesOrder_Type` | No |

---

## Entity: `SalesOrder_Type`
- **Primary Key**: `SalesOrder`

### Properties
| Property Name | Type | Nullable | Max Length |
| --- | --- | --- | --- |
| AccountingDocExternalReference | `Edm.String` | No | 16 |
| AdditionalCustomerGroup1 | `Edm.String` | No | 3 |
| AdditionalCustomerGroup2 | `Edm.String` | No | 3 |
| AdditionalCustomerGroup3 | `Edm.String` | No | 3 |
| AdditionalCustomerGroup4 | `Edm.String` | No | 3 |
| AdditionalCustomerGroup5 | `Edm.String` | No | 3 |
| AssignmentReference | `Edm.String` | No | 18 |
| BillingCompanyCode | `Edm.String` | No | 4 |
| BillingDocumentDate | `Edm.Date` | Yes | - |
| BusinessSolutionOrder | `Edm.String` | No | 10 |
| CompleteDeliveryIsDefined | `Edm.Boolean` | No | - |
| ControllingArea | `Edm.String` | No | 4 |
| CreatedByUser | `Edm.String` | No | 12 |
| CreationDate | `Edm.Date` | Yes | - |
| CreationTime | `Edm.TimeOfDay` | No | - |
| CustomerAccountAssignmentGroup | `Edm.String` | No | 2 |
| CustomerCreditAccount | `Edm.String` | No | 10 |
| CustomerGroup | `Edm.String` | No | 2 |
| CustomerPaymentTerms | `Edm.String` | No | 4 |
| CustomerPriceGroup | `Edm.String` | No | 2 |
| CustomerPurchaseOrderDate | `Edm.Date` | Yes | - |
| CustomerPurchaseOrderType | `Edm.String` | No | 4 |
| DeliveryBlockReason | `Edm.String` | No | 2 |
| DeliveryDateTypeRule | `Edm.String` | No | 1 |
| DistributionChannel | `Edm.String` | No | 2 |
| FixedValueDate | `Edm.Date` | Yes | - |
| HdrGeneralIncompletionStatus | `Edm.String` | No | 1 |
| HeaderBillingBlockReason | `Edm.String` | No | 2 |
| IncotermsClassification | `Edm.String` | No | 3 |
| IncotermsLocation1 | `Edm.String` | No | 70 |
| IncotermsLocation2 | `Edm.String` | No | 70 |
| IncotermsVersion | `Edm.String` | No | 4 |
| IsEUTriangularDeal | `Edm.Boolean` | No | - |
| LastChangeDate | `Edm.Date` | Yes | - |
| LastChangeDateTime | `Edm.DateTimeOffset` | Yes | - |
| LastChangedByUser | `Edm.String` | No | 12 |
| OrganizationDivision | `Edm.String` | No | 2 |
| OverallBillingBlockStatus | `Edm.String` | No | 1 |
| OverallChmlCmplncStatus | `Edm.String` | No | 1 |
| OverallDangerousGoodsStatus | `Edm.String` | No | 1 |
| OverallDeliveryBlockStatus | `Edm.String` | No | 1 |
| OverallDeliveryStatus | `Edm.String` | No | 1 |
| OverallOrdReltdBillgStatus | `Edm.String` | No | 1 |
| OverallSDDocReferenceStatus | `Edm.String` | No | 1 |
| OverallSDDocumentRejectionSts | `Edm.String` | No | 1 |
| OverallSDProcessStatus | `Edm.String` | No | 1 |
| OverallSafetyDataSheetStatus | `Edm.String` | No | 1 |
| OverallTrdCmplncEmbargoSts | `Edm.String` | No | 1 |
| OvrlItmGeneralIncompletionSts | `Edm.String` | No | 1 |
| OvrlTrdCmplncLegalCtrlChkSts | `Edm.String` | No | 1 |
| OvrlTrdCmplncSnctndListChkSts | `Edm.String` | No | 1 |
| PaymentMethod | `Edm.String` | No | 1 |
| PriceListType | `Edm.String` | No | 2 |
| PricingDate | `Edm.Date` | Yes | - |
| PurchaseOrderByCustomer | `Edm.String` | No | 35 |
| PurchaseOrderByShipToParty | `Edm.String` | No | 35 |
| ReceivingPoint | `Edm.String` | No | 25 |
| ReferenceDistributionChannel | `Edm.String` | No | 2 |
| ReferenceSDDocument | `Edm.String` | No | 10 |
| RequestedDeliveryDate | `Edm.Date` | Yes | - |
| SAP__Messages | `Collection(com.sap.gateway.srvd_a2x.api_salesorder.v0001.SAP__Message)` | No | - |
| SDDocumentReason | `Edm.String` | No | 3 |
| SDPricingProcedure | `Edm.String` | No | 6 |
| SalesDistrict | `Edm.String` | No | 6 |
| SalesDocApprovalStatus | `Edm.String` | No | 1 |
| SalesGroup | `Edm.String` | No | 3 |
| SalesOffice | `Edm.String` | No | 4 |
| SalesOrder | `Edm.String` | No | 10 |
| SalesOrderApprovalReason | `Edm.String` | No | 4 |
| SalesOrderDate | `Edm.Date` | Yes | - |
| SalesOrderDownPaymentStatus | `Edm.String` | No | 1 |
| SalesOrderProcessingType | `Edm.String` | No | 1 |
| SalesOrderType | `Edm.String` | No | 4 |
| SalesOrganization | `Edm.String` | No | 4 |
| ServicesRenderedDate | `Edm.Date` | Yes | - |
| ShippingCondition | `Edm.String` | No | 2 |
| ShippingType | `Edm.String` | No | 2 |
| SlsDocIsRlvtForProofOfDeliv | `Edm.Boolean` | No | - |
| SoldToParty | `Edm.String` | No | 10 |
| TaxDepartureCountry | `Edm.String` | No | 3 |
| TotalBlockStatus | `Edm.String` | No | 1 |
| TotalCreditCheckStatus | `Edm.String` | No | 1 |
| TotalNetAmount | `Edm.Decimal` | No | - |
| TransactionCurrency | `Edm.String` | No | 3 |
| VATRegistrationCountry | `Edm.String` | No | 3 |

### Navigation Properties
| Navigation Property | Target Entity | Is Collection |
| --- | --- | --- |
| _Item | `SalesOrderItem_Type` | Yes |
| _Partner | `SalesOrderPartner_Type` | Yes |
| _PricingElement | `SalesOrderPricingElement_Type` | Yes |

---

