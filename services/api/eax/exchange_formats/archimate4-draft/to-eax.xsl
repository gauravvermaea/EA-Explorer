<?xml version="1.0" encoding="UTF-8"?>
<!--
  The proposed ArchiMate 4 exchange format into EA Explorer's XML (eax-model/1) (Release 19.8, D1255).
  The metamodel it makes is partial (complete="false"): the types, relationship types, attributes and allowed
  relationships the file uses, one per use (EA Explorer keeps each once). EA Explorer completes it from the root
  metamodel named in built_on, ArchiMate 4, so a new model or a merge gets the whole ArchiMate 4 metamodel.
  * An element is an entity of its type; one with a specialization is an entity of the type named by it (sp-<code>
    is EA Explorer's own; another tool's specialization becomes a type named after it, drawn as its concept type).
  * AndJunction and OrJunction: a Junction with its Junction Kind. A domain attribute: the Domain value.
  * Properties are values; Display ID, Status and Parent (pd-display_id, pd-status, pd-parent) are the entity's own fields.
  * Identifiers lose EA Explorer's "id-" so a file it wrote comes back with its keys; another tool's stay as they are.
  It reads nothing but the document it is given (run with every access denied).
-->
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:a="urn:archimate4-exchange:draft-1"
                xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns="urn:eaexplorer:model:1"
                exclude-result-prefixes="a xsi">
  <xsl:output method="xml" indent="yes" encoding="UTF-8"/>

  <xsl:variable name="a4" select="' Role:common Collaboration:common Path:common Service:common Process:common Function:common Event:common Grouping:common Location:common BusinessActor:business BusinessInterface:business BusinessObject:business Product:business ApplicationComponent:application ApplicationInterface:application DataObject:application Node:technology Device:technology SystemSoftware:technology TechnologyInterface:technology CommunicationNetwork:technology DistributionNetwork:technology Equipment:technology Facility:technology Artifact:technology Material:technology Resource:strategy Capability:strategy ValueStream:strategy CourseOfAction:strategy Stakeholder:motivation Driver:motivation Assessment:motivation Goal:motivation Outcome:motivation Principle:motivation Requirement:motivation Meaning:motivation Value:motivation WorkPackage:implementation_migration Deliverable:implementation_migration Plateau:implementation_migration '"/>
  <xsl:variable name="odd" select="' -.&amp;/()[]{},;:!?#@*+=&lt;&gt;|\~`$%^'"/>
  <xsl:variable name="under" select="'___________________________________'"/>

  <xsl:key name="el" match="a:element" use="@identifier"/>
  <xsl:key name="sp" match="a:specialization" use="@identifier"/>

  <!-- an identifier as an EA Explorer key -->
  <xsl:template name="key">
    <xsl:param name="id"/>
    <xsl:choose>
      <xsl:when test="starts-with($id, 'id-')"><xsl:value-of select="substring-after($id, 'id-')"/></xsl:when>
      <xsl:otherwise><xsl:value-of select="$id"/></xsl:otherwise>
    </xsl:choose>
  </xsl:template>

  <!-- a code from an identifier or a name: letters, digits and _ -->
  <xsl:template name="code">
    <xsl:param name="text"/>
    <xsl:variable name="c" select="translate(normalize-space($text), $odd, $under)"/>
    <xsl:choose>
      <xsl:when test="contains('0123456789_', substring($c, 1, 1))">T<xsl:value-of select="$c"/></xsl:when>
      <xsl:otherwise><xsl:value-of select="$c"/></xsl:otherwise>
    </xsl:choose>
  </xsl:template>

  <!-- an element's entity type code -->
  <xsl:template name="tcode">
    <xsl:param name="el"/>
    <xsl:choose>
      <xsl:when test="$el/@xsi:type = 'AndJunction' or $el/@xsi:type = 'OrJunction'">Junction</xsl:when>
      <xsl:when test="$el/@specializationRef and starts-with($el/@specializationRef, 'sp-')">
        <xsl:value-of select="substring-after($el/@specializationRef, 'sp-')"/>
      </xsl:when>
      <xsl:when test="$el/@specializationRef">
        <xsl:call-template name="code"><xsl:with-param name="text" select="key('sp', $el/@specializationRef)/a:name[1]"/></xsl:call-template>
      </xsl:when>
      <xsl:otherwise><xsl:value-of select="$el/@xsi:type"/></xsl:otherwise>
    </xsl:choose>
  </xsl:template>

  <!-- a property definition's attribute code -->
  <xsl:template name="acode">
    <xsl:param name="ref"/>
    <xsl:choose>
      <xsl:when test="starts-with($ref, 'pd-')"><xsl:value-of select="substring-after($ref, 'pd-')"/></xsl:when>
      <xsl:otherwise><xsl:call-template name="code"><xsl:with-param name="text" select="$ref"/></xsl:call-template></xsl:otherwise>
    </xsl:choose>
  </xsl:template>

  <xsl:template match="/a:model">
    <model format="eax-model/1">
      <manifest format="eax-package/1" product="ArchiMate 4 exchange (draft)">
        <model name="{normalize-space(a:name[1])}" kind="project" version="{@version}" framework="ArchiMate 4">
          <xsl:if test="a:documentation"><description><xsl:value-of select="a:documentation[1]"/></description></xsl:if>
        </model>
        <built_on name="ArchiMate 4"/>
        <counts entity_types="0" entities="0" relationships="0"/>
      </manifest>
      <metamodel format="eax-metamodel/1" name="{normalize-space(a:name[1])}" framework="ArchiMate 4" complete="false">
        <domains>
          <domain code="common" name="Common"/><domain code="business" name="Business"/>
          <domain code="application" name="Application"/><domain code="technology" name="Technology"/>
          <domain code="strategy" name="Strategy"/><domain code="motivation" name="Motivation"/>
          <domain code="implementation_migration" name="Implementation &amp; Migration"/>
        </domains>
        <pick_lists>
          <pick_list code="JunctionKind" name="Junction Kind"><value>And</value><value>Or</value></pick_list>
          <pick_list code="DomainList" name="Domain"><value>Business</value><value>Application</value><value>Technology</value></pick_list>
        </pick_lists>
        <attributes>
          <attribute code="JunctionKind" name="Junction Kind" data_type="list" pick_list="JunctionKind"/>
          <attribute code="Domain" name="Domain" data_type="list" pick_list="DomainList"/>
          <xsl:for-each select="a:propertyDefinitions/a:propertyDefinition[@identifier != 'pd-display_id' and @identifier != 'pd-status' and @identifier != 'pd-parent']">
            <attribute name="{normalize-space(a:name[1])}">
              <xsl:attribute name="code"><xsl:call-template name="acode"><xsl:with-param name="ref" select="@identifier"/></xsl:call-template></xsl:attribute>
              <xsl:attribute name="data_type">
                <xsl:choose>
                  <xsl:when test="@type = 'number'">decimal</xsl:when>
                  <xsl:when test="@type = 'currency'">currency</xsl:when>
                  <xsl:when test="@type = 'date'">date</xsl:when>
                  <xsl:when test="@type = 'boolean'">boolean</xsl:when>
                  <xsl:otherwise>text</xsl:otherwise>
                </xsl:choose>
              </xsl:attribute>
            </attribute>
          </xsl:for-each>
        </attributes>
        <entity_types>
          <!-- one per element: EA Explorer keeps each code once, with every attribute any of them used -->
          <xsl:for-each select="a:elements/a:element">
            <xsl:variable name="concept">
              <xsl:choose>
                <xsl:when test="@xsi:type = 'AndJunction' or @xsi:type = 'OrJunction'">Junction</xsl:when>
                <xsl:when test="@specializationRef and key('sp', @specializationRef)/@conceptType"><xsl:value-of select="key('sp', @specializationRef)/@conceptType"/></xsl:when>
                <xsl:otherwise><xsl:value-of select="@xsi:type"/></xsl:otherwise>
              </xsl:choose>
            </xsl:variable>
            <entity_type notation="{$concept}">
              <xsl:attribute name="code"><xsl:call-template name="tcode"><xsl:with-param name="el" select="."/></xsl:call-template></xsl:attribute>
              <xsl:attribute name="name">
                <xsl:choose>
                  <xsl:when test="@specializationRef and key('sp', @specializationRef)"><xsl:value-of select="normalize-space(key('sp', @specializationRef)/a:name[1])"/></xsl:when>
                  <xsl:otherwise><xsl:value-of select="$concept"/></xsl:otherwise>
                </xsl:choose>
              </xsl:attribute>
              <xsl:attribute name="domain">
                <xsl:variable name="d" select="substring-before(substring-after($a4, concat(' ', $concept, ':')), ' ')"/>
                <xsl:choose><xsl:when test="$d != ''"><xsl:value-of select="$d"/></xsl:when><xsl:otherwise>common</xsl:otherwise></xsl:choose>
              </xsl:attribute>
              <xsl:if test="$concept = 'Junction'"><xsl:attribute name="connector">true</xsl:attribute></xsl:if>
              <xsl:if test="$concept = 'Junction'"><item attribute="JunctionKind"/></xsl:if>
              <xsl:if test="@domain"><item attribute="Domain"/></xsl:if>
              <xsl:for-each select="a:properties/a:property[@propertyDefinitionRef != 'pd-display_id' and @propertyDefinitionRef != 'pd-status' and @propertyDefinitionRef != 'pd-parent']">
                <item><xsl:attribute name="attribute"><xsl:call-template name="acode"><xsl:with-param name="ref" select="@propertyDefinitionRef"/></xsl:call-template></xsl:attribute></item>
              </xsl:for-each>
            </entity_type>
          </xsl:for-each>
        </entity_types>
        <relationship_types>
          <xsl:for-each select="a:relationships/a:relationship">
            <relationship_type code="{@xsi:type}" name="{@xsi:type}" verb="{translate(@xsi:type, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')}">
              <xsl:attribute name="directed"><xsl:value-of select="@xsi:type != 'Association' or @isDirected = 'true'"/></xsl:attribute>
              <xsl:for-each select="a:properties/a:property[@propertyDefinitionRef != 'pd-display_id' and @propertyDefinitionRef != 'pd-status' and @propertyDefinitionRef != 'pd-parent']">
                <item><xsl:attribute name="attribute"><xsl:call-template name="acode"><xsl:with-param name="ref" select="@propertyDefinitionRef"/></xsl:call-template></xsl:attribute></item>
              </xsl:for-each>
            </relationship_type>
          </xsl:for-each>
        </relationship_types>
        <allowed_relationships>
          <xsl:for-each select="a:relationships/a:relationship[key('el', @source) and key('el', @target)]">
            <allowed relationship="{@xsi:type}">
              <xsl:attribute name="source"><xsl:call-template name="tcode"><xsl:with-param name="el" select="key('el', current()/@source)"/></xsl:call-template></xsl:attribute>
              <xsl:attribute name="target"><xsl:call-template name="tcode"><xsl:with-param name="el" select="key('el', current()/@target)"/></xsl:call-template></xsl:attribute>
              <xsl:if test="@sourceMultiplicity"><xsl:attribute name="source_multiplicity"><xsl:value-of select="@sourceMultiplicity"/></xsl:attribute></xsl:if>
              <xsl:if test="@targetMultiplicity"><xsl:attribute name="target_multiplicity"><xsl:value-of select="@targetMultiplicity"/></xsl:attribute></xsl:if>
            </allowed>
          </xsl:for-each>
        </allowed_relationships>
        <rules/>
      </metamodel>
      <content>
        <entities>
          <xsl:for-each select="a:elements/a:element">
            <entity>
              <xsl:attribute name="type"><xsl:call-template name="tcode"><xsl:with-param name="el" select="."/></xsl:call-template></xsl:attribute>
              <xsl:attribute name="key"><xsl:call-template name="key"><xsl:with-param name="id" select="@identifier"/></xsl:call-template></xsl:attribute>
              <xsl:call-template name="fields"/>
              <name>
                <xsl:choose>
                  <xsl:when test="normalize-space(a:name[1])"><xsl:value-of select="a:name[1]"/></xsl:when>
                  <xsl:when test="@xsi:type = 'OrJunction'">Or junction</xsl:when>
                  <xsl:when test="@xsi:type = 'AndJunction'">And junction</xsl:when>
                  <xsl:otherwise><xsl:value-of select="@xsi:type"/></xsl:otherwise>
                </xsl:choose>
              </name>
              <xsl:if test="a:documentation"><description><xsl:value-of select="a:documentation[1]"/></description></xsl:if>
              <xsl:if test="@xsi:type = 'OrJunction'"><value attribute="JunctionKind">Or</value></xsl:if>
              <xsl:if test="@xsi:type = 'AndJunction'"><value attribute="JunctionKind">And</value></xsl:if>
              <xsl:if test="@domain"><value attribute="Domain"><xsl:value-of select="@domain"/></value></xsl:if>
              <xsl:call-template name="values"/>
            </entity>
          </xsl:for-each>
        </entities>
        <relationships>
          <xsl:for-each select="a:relationships/a:relationship[key('el', @source) and key('el', @target)]">
            <relationship type="{@xsi:type}">
              <xsl:attribute name="key"><xsl:call-template name="key"><xsl:with-param name="id" select="@identifier"/></xsl:call-template></xsl:attribute>
              <xsl:attribute name="source"><xsl:call-template name="key"><xsl:with-param name="id" select="@source"/></xsl:call-template></xsl:attribute>
              <xsl:attribute name="target"><xsl:call-template name="key"><xsl:with-param name="id" select="@target"/></xsl:call-template></xsl:attribute>
              <xsl:call-template name="fields"/>
              <xsl:if test="a:name"><name><xsl:value-of select="a:name[1]"/></name></xsl:if>
              <xsl:if test="a:documentation"><description><xsl:value-of select="a:documentation[1]"/></description></xsl:if>
              <xsl:call-template name="values"/>
            </relationship>
          </xsl:for-each>
        </relationships>
      </content>
    </model>
  </xsl:template>

  <xsl:template name="fields">
    <xsl:variable name="d" select="a:properties/a:property[@propertyDefinitionRef = 'pd-display_id']/a:value[1]"/>
    <xsl:variable name="s" select="a:properties/a:property[@propertyDefinitionRef = 'pd-status']/a:value[1]"/>
    <xsl:if test="normalize-space($d)"><xsl:attribute name="display_id"><xsl:value-of select="$d"/></xsl:attribute></xsl:if>
    <xsl:if test="normalize-space($s)"><xsl:attribute name="status"><xsl:value-of select="$s"/></xsl:attribute></xsl:if>
    <xsl:variable name="p" select="a:properties/a:property[@propertyDefinitionRef = 'pd-parent']/a:value[1]"/>
    <xsl:if test="normalize-space($p)"><xsl:attribute name="parent"><xsl:call-template name="key"><xsl:with-param name="id" select="normalize-space($p)"/></xsl:call-template></xsl:attribute></xsl:if>
  </xsl:template>

  <xsl:template name="values">
    <xsl:for-each select="a:properties/a:property[@propertyDefinitionRef != 'pd-display_id' and @propertyDefinitionRef != 'pd-status' and @propertyDefinitionRef != 'pd-parent']">
      <value>
        <xsl:attribute name="attribute"><xsl:call-template name="acode"><xsl:with-param name="ref" select="@propertyDefinitionRef"/></xsl:call-template></xsl:attribute>
        <xsl:value-of select="a:value[1]"/>
      </value>
    </xsl:for-each>
  </xsl:template>
</xsl:stylesheet>
