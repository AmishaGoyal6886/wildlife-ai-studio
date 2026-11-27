import React from "react";
import { Species, name } from "./types";

export function ScientificName({species}: {species: Species}) {
  return species.scientific && species.scientific !== name(species)
    ? <i className="scientific-name">{species.scientific}</i>
    : null;
}

export function SpeciesName({species}: {species: Species}) {
  return <span className="taxon-name"><b>{name(species)}</b><ScientificName species={species}/></span>;
}
