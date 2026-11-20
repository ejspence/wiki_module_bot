<?xml version="1.0"?>
<xsl:stylesheet 
  version="1.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
>

<xsl:output method="text" />

<!-- One row per module; versions are split into one column per StdEnv. -->
<xsl:key name="module-by-stack" match="module" use="concat(normalize-space(module_name), '|', normalize-space(stack))" />

<!-- Compute the distinct stacks once; the row loop reuses this node-set. -->
<xsl:variable name="stacks" select="//module/stack[not(. = preceding::stack)]" />

<xsl:template match="/">
  <xsl:text>{| class="wikitable sortable" style="width:85%"&#x0D;&#x0A;</xsl:text>
  <xsl:text>! style="width: 20%" align="center" | Module&#x0D;&#x0A;</xsl:text>
  <xsl:text>! style="width: 10%" align="center" | Type&#x0D;&#x0A;</xsl:text>
  <!-- One column per Stack; '-' (unknown stack) is shown last, as Other. -->
  <xsl:for-each select="$stacks">
    <xsl:sort select="number(normalize-space(.) = '-')" data-type="number" />
    <xsl:sort select="." />
    <xsl:text>! style="width: 12%" align="center" | </xsl:text>
    <xsl:choose>
      <xsl:when test="normalize-space(.) = '-'">Other</xsl:when>
      <xsl:otherwise><xsl:value-of select="normalize-space(.)" /></xsl:otherwise>
    </xsl:choose>
    <xsl:text>&#x0D;&#x0A;</xsl:text>
  </xsl:for-each>
  <xsl:text>! align="center" | Description&#x0D;&#x0A;</xsl:text>
  <xsl:apply-templates select="root/module" />
  <xsl:text>|}</xsl:text>
</xsl:template>

<xsl:template match="module">
  <xsl:variable name="modname" select="normalize-space(./module_name)" />
  <xsl:if test="not(preceding-sibling::module[normalize-space(module_name) = $modname])">
    <xsl:variable name="group" select="../module[normalize-space(module_name) = $modname]" />
    <!-- The generator sorts a module's stacks oldest first, so the last one is the newest. -->
    <xsl:variable name="rep" select="$group[last()]" />
    <xsl:text>|-&#x0D;&#x0A;</xsl:text>

    <!-- Output Module column -->
    <xsl:text>| align="center" | [</xsl:text>
    <xsl:value-of select="normalize-space($rep/site)" />
    <xsl:text> </xsl:text>
    <xsl:value-of select="$modname" />
    <xsl:text>]</xsl:text>
    <xsl:text>&#x0D;&#x0A;</xsl:text>

    <!-- Output type column -->
    <xsl:text>| align="center" | </xsl:text>
    <xsl:value-of select="normalize-space($rep/type)" />
    <xsl:text>&#x0D;&#x0A;</xsl:text>

    <!-- Output one version column per StdEnv, in the same order as the header -->
    <xsl:for-each select="$stacks">
      <xsl:sort select="number(normalize-space(.) = '-')" data-type="number" />
      <xsl:sort select="." />
      <xsl:variable name="stack" select="normalize-space(.)" />
      <xsl:text>| align="center" | </xsl:text>
      <xsl:value-of select="key('module-by-stack', concat($modname, '|', $stack))/version" />
      <xsl:text>&#x0D;&#x0A;</xsl:text>
    </xsl:for-each>

    <!-- Output Description column; like before, from the newest stack -->
    <xsl:text>| </xsl:text>
    <xsl:if test="string-length(normalize-space($rep/wikipage))>0">
      <xsl:text>Documentation: </xsl:text>
      <xsl:text>[[</xsl:text>
      <xsl:value-of select="normalize-space($rep/wikipage)" />
      <xsl:text>]]</xsl:text>
    </xsl:if>
    <xsl:text>&lt;div class="mw-collapsible mw-collapsed" style="white-space: pre-line;"&gt;</xsl:text>
    <xsl:call-template name="output-line-break" />
    <xsl:value-of select="normalize-space($rep/help)" />
    <xsl:call-template name="output-line-break" />
    <xsl:call-template name="output-line-break" />
    <xsl:call-template name="output-line-break" />
    <xsl:text>&lt;/div&gt;</xsl:text>
    <xsl:text>&#x0D;&#x0A;</xsl:text>
  </xsl:if>
</xsl:template>

<xsl:template name="output-line-break">
  <xsl:text>&lt;br /&gt;</xsl:text>
</xsl:template>

<xsl:template match="@*|text()|processing-instruction()|comment()" />

</xsl:stylesheet>
