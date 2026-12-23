<?xml version="1.0" encoding="UTF-8"?>
<!--
  EA Explorer's XML (eax-model/1) into the proposed ArchiMate 4 exchange format (Release 19.8, D1255).
  * An entity goes out as the ArchiMate 4 element its type is drawn as (the type's notation; else its code when that is
    one of the 42). A type that is not itself one of the 42 (Contract, Control, a type of your own) goes out as its
    notation with a specialization named after it, so nothing is lost and it comes back as the same type.
    An entity whose type has no ArchiMate notation is left out (a plain box is not ArchiMate).
  * A junction goes out as AndJunction or OrJunction (its Junction Kind).
  * A Common element's Domain value (Business, Application, Technology) becomes its domain attribute.
  * Every other value is a property; display ID, status and parent (its identifier) are properties too.
  * A relationship goes out when both its ends do and its type is one of ArchiMate 4's eleven; its multiplicity is the
    metamodel's for that source type, relationship and target type.
  * The folders (organizations) are the domains.
  It reads nothing but the document it is given (run with every access denied).
-->
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:e="urn:eaexplorer:model:1"
                xmlns="urn:archimate4-exchange:draft-1" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                exclude-result-prefixes="e">
  <xsl:output method="xml" indent="yes" encoding="UTF-8"/>

  <!-- the 42 elements of ArchiMate 4 and their domains -->
  <xsl:variable name="a4" select="' Role:common Collaboration:common Path:common Service:common Process:common Function:common Event:common Grouping:common Location:common BusinessActor:business BusinessInterface:business BusinessObject:business Product:business ApplicationComponent:application ApplicationInterface:application DataObject:application Node:technology Device:technology SystemSoftware:technology TechnologyInterface:technology CommunicationNetwork:technology DistributionNetwork:technology Equipment:technology Facility:technology Artifact:technology Material:technology Resource:strategy Capability:strategy ValueStream:strategy CourseOfAction:strategy Stakeholder:motivation Driver:motivation Assessment:motivation Goal:motivation Outcome:motivation Principle:motivation Requirement:motivation Meaning:motivation Value:motivation WorkPackage:implementation_migration Deliverable:implementation_migration Plateau:implementation_migration '"/>
  <xsl:variable name="rels" select="' Composition Aggregation Assignment Realization Serving Access Influence Association Triggering Flow Specialization '"/>
  <xsl:variable name="domains" select="' Business Application Technology Strategy Motivation ImplementationMigration '"/>

  <xsl:key name="type" match="e:entity_type" use="@code"/>
  <xsl:key name="entity" match="e:entity" use="@key"/>
  <xsl:key name="attr" match="e:metamodel/e:attributes/e:attribute" use="@code"/>
  <xsl:key name="allowed" match="e:allowed" use="concat(@source, '|', @relationship, '|', @target)"/>
  <xsl:key name="used-attr" match="e:entity/e:value[@attribute != 'Domain' and @attribute != 'JunctionKind'] | e:relationship/e:value" use="@attribute"/>
  <xsl:key name="by-type" match="e:entity" use="@type"/>

  <!-- an entity type's ArchiMate 4 element, or '' when it has none -->
  <xsl:template name="a4type">
    <xsl:param name="code"/>
    <xsl:variable name="t" select="key('type', $code)"/>
    <xsl:choose>
      <xsl:when test="$t/@connector = 'true' or $t/@notation = 'Junction'">Junction</xsl:when>
      <xsl:when test="$t/@notation != '' and contains($a4, concat(' ', $t/@notation, ':'))"><xsl:value-of select="$t/@notation"/></xsl:when>
      <xsl:when test="contains($a4, concat(' ', $code, ':'))"><xsl:value-of select="$code"/></xsl:when>
    </xsl:choose>
  </xsl:template>

  <xsl:template name="id"><xsl:param name="key"/><xsl:value-of select="concat('id-', translate($key, ' :/#?&amp;', '______'))"/></xsl:template>

  <xsl:template match="/e:model">
    <model identifier="id-model"
           version="{e:manifest/e:model/@version}" archimateVersion="4.0">
      <name xml:lang="en"><xsl:value-of select="e:manifest/e:model/@name"/></name>
      <xsl:if test="normalize-space(e:manifest/e:model/e:description)">
        <documentation xml:lang="en"><xsl:value-of select="e:manifest/e:model/e:description"/></documentation>
      </xsl:if>
      <elements>
        <xsl:for-each select="e:content/e:entities/e:entity">
          <xsl:variable name="t"><xsl:call-template name="a4type"><xsl:with-param name="code" select="@type"/></xsl:call-template></xsl:variable>
          <xsl:if test="$t != ''">
            <xsl:variable name="dom" select="string(e:value[@attribute = 'Domain'])"/>
              <element>
              <xsl:attribute name="identifier"><xsl:call-template name="id"><xsl:with-param name="key" select="@key"/></xsl:call-template></xsl:attribute>
              <xsl:attribute name="xsi:type">
                <xsl:choose>
                  <xsl:when test="$t = 'Junction' and e:value[@attribute = 'JunctionKind'] = 'Or'">OrJunction</xsl:when>
                  <xsl:when test="$t = 'Junction'">AndJunction</xsl:when>
                  <xsl:otherwise><xsl:value-of select="$t"/></xsl:otherwise>
                </xsl:choose>
              </xsl:attribute>
              <xsl:choose>
                <xsl:when test="contains($a4, concat(' ', $t, ':common ')) and $dom != '' and contains($domains, concat(' ', $dom, ' '))">
                  <xsl:attribute name="domain"><xsl:value-of select="$dom"/></xsl:attribute>
                </xsl:when>
              </xsl:choose>
              <xsl:if test="$t != 'Junction' and $t != @type">
                <xsl:attribute name="specializationRef">sp-<xsl:value-of select="@type"/></xsl:attribute>
              </xsl:if>
              <xsl:if test="$t != 'Junction' or normalize-space(e:name)">
                <name xml:lang="en"><xsl:value-of select="e:name"/></name>
              </xsl:if>
              <xsl:if test="normalize-space(e:description)">
                <documentation xml:lang="en"><xsl:value-of select="e:description"/></documentation>
              </xsl:if>
              <xsl:call-template name="properties"/>
            </element>
          </xsl:if>
        </xsl:for-each>
      </elements>
      <relationships>
        <xsl:for-each select="e:content/e:relationships/e:relationship[contains($rels, concat(' ', @type, ' '))]">
          <xsl:variable name="s" select="key('entity', @source)"/>
          <xsl:variable name="g" select="key('entity', @target)"/>
          <xsl:variable name="st"><xsl:call-template name="a4type"><xsl:with-param name="code" select="$s/@type"/></xsl:call-template></xsl:variable>
          <xsl:variable name="gt"><xsl:call-template name="a4type"><xsl:with-param name="code" select="$g/@type"/></xsl:call-template></xsl:variable>
          <xsl:if test="$s and $g and $st != '' and $gt != ''">
            <xsl:variable name="al" select="key('allowed', concat($s/@type, '|', @type, '|', $g/@type))"/>
            <relationship xsi:type="{@type}">
              <xsl:attribute name="identifier"><xsl:call-template name="id"><xsl:with-param name="key" select="@key"/></xsl:call-template></xsl:attribute>
              <xsl:attribute name="source"><xsl:call-template name="id"><xsl:with-param name="key" select="@source"/></xsl:call-template></xsl:attribute>
              <xsl:attribute name="target"><xsl:call-template name="id"><xsl:with-param name="key" select="@target"/></xsl:call-template></xsl:attribute>
              <xsl:if test="$al/@source_multiplicity"><xsl:attribute name="sourceMultiplicity"><xsl:value-of select="$al/@source_multiplicity"/></xsl:attribute></xsl:if>
              <xsl:if test="$al/@target_multiplicity"><xsl:attribute name="targetMultiplicity"><xsl:value-of select="$al/@target_multiplicity"/></xsl:attribute></xsl:if>
              <xsl:if test="normalize-space(e:name)"><name xml:lang="en"><xsl:value-of select="e:name"/></name></xsl:if>
              <xsl:if test="normalize-space(e:description)"><documentation xml:lang="en"><xsl:value-of select="e:description"/></documentation></xsl:if>
              <xsl:call-template name="properties"/>
            </relationship>
          </xsl:if>
        </xsl:for-each>
      </relationships>
      <organizations>
        <xsl:for-each select="e:metamodel/e:domains/e:domain">
          <xsl:variable name="d" select="@code"/>
          <xsl:variable name="mine" select="/e:model/e:content/e:entities/e:entity[key('type', @type)/@domain = $d]"/>
          <xsl:if test="$mine">
            <item>
              <label xml:lang="en"><xsl:value-of select="@name"/></label>
              <xsl:for-each select="$mine">
                <xsl:variable name="t"><xsl:call-template name="a4type"><xsl:with-param name="code" select="@type"/></xsl:call-template></xsl:variable>
                <xsl:if test="$t != ''">
                  <item><xsl:attribute name="identifierRef"><xsl:call-template name="id"><xsl:with-param name="key" select="@key"/></xsl:call-template></xsl:attribute></item>
                </xsl:if>
              </xsl:for-each>
            </item>
          </xsl:if>
        </xsl:for-each>
      </organizations>
      <propertyDefinitions>
        <propertyDefinition identifier="pd-display_id" type="string"><name xml:lang="en">Display ID</name></propertyDefinition>
        <propertyDefinition identifier="pd-status" type="string"><name xml:lang="en">Status</name></propertyDefinition>
        <propertyDefinition identifier="pd-parent" type="string"><name xml:lang="en">Parent (its identifier)</name></propertyDefinition>
        <xsl:for-each select="(//e:entity/e:value | //e:relationship/e:value)[@attribute != 'Domain' and @attribute != 'JunctionKind'][generate-id() = generate-id(key('used-attr', @attribute)[1])]">
          <xsl:variable name="a" select="key('attr', @attribute)"/>
          <propertyDefinition identifier="pd-{@attribute}">
            <xsl:attribute name="type">
              <xsl:choose>
                <xsl:when test="$a/@data_type = 'integer' or $a/@data_type = 'decimal' or $a/@data_type = 'percent'">number</xsl:when>
                <xsl:when test="$a/@data_type = 'currency'">currency</xsl:when>
                <xsl:when test="$a/@data_type = 'date'">date</xsl:when>
                <xsl:when test="$a/@data_type = 'boolean'">boolean</xsl:when>
                <xsl:otherwise>string</xsl:otherwise>
              </xsl:choose>
            </xsl:attribute>
            <name xml:lang="en"><xsl:value-of select="$a/@name"/><xsl:if test="not($a/@name)"><xsl:value-of select="@attribute"/></xsl:if></name>
          </propertyDefinition>
        </xsl:for-each>
      </propertyDefinitions>
      <specializations>
        <xsl:for-each select="e:metamodel/e:entity_types/e:entity_type[key('by-type', @code)]">
          <xsl:variable name="t"><xsl:call-template name="a4type"><xsl:with-param name="code" select="@code"/></xsl:call-template></xsl:variable>
          <xsl:if test="$t != '' and $t != 'Junction' and $t != @code">
            <specialization identifier="sp-{@code}" conceptType="{$t}">
              <name xml:lang="en"><xsl:value-of select="@name"/></name>
              <xsl:if test="normalize-space(e:description)"><documentation xml:lang="en"><xsl:value-of select="e:description"/></documentation></xsl:if>
            </specialization>
          </xsl:if>
        </xsl:for-each>
      </specializations>
    </model>
  </xsl:template>

  <!-- an entity's or relationship's values, display ID and status as properties -->
  <xsl:template name="properties">
    <xsl:variable name="vals" select="e:value[@attribute != 'Domain' and @attribute != 'JunctionKind']"/>
    <xsl:if test="$vals or @display_id or @status or @parent">
      <properties>
        <xsl:if test="@display_id"><property propertyDefinitionRef="pd-display_id"><value><xsl:value-of select="@display_id"/></value></property></xsl:if>
        <xsl:if test="@status"><property propertyDefinitionRef="pd-status"><value><xsl:value-of select="@status"/></value></property></xsl:if>
        <xsl:if test="@parent and key('entity', @parent)"><property propertyDefinitionRef="pd-parent"><value><xsl:call-template name="id"><xsl:with-param name="key" select="@parent"/></xsl:call-template></value></property></xsl:if>
        <xsl:for-each select="$vals">
          <property propertyDefinitionRef="pd-{@attribute}"><value><xsl:value-of select="."/></value></property>
        </xsl:for-each>
      </properties>
    </xsl:if>
  </xsl:template>
</xsl:stylesheet>
