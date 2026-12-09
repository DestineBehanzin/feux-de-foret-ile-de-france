{#
  Classe de danger d'un indice IFM (FWI), selon la classification de l'EFFIS
  (European Forest Fire Information System), utilisée par Copernicus :
  très faible < 5,2 ; faible 5,2-11,2 ; modéré 11,2-21,3 ; élevé 21,3-38 ; très élevé 38-50 ; extrême ≥ 50.
  La borne supérieure de chaque classe est exclue.
#}
{% macro classe_danger_effis(colonne) %}
    case
        when {{ colonne }} is null then null
        when {{ colonne }} < 5.2  then '1 - très faible'
        when {{ colonne }} < 11.2 then '2 - faible'
        when {{ colonne }} < 21.3 then '3 - modéré'
        when {{ colonne }} < 38.0 then '4 - élevé'
        when {{ colonne }} < 50.0 then '5 - très élevé'
        else '6 - extrême'
    end
{% endmacro %}