-- MySQL Workbench Forward Engineering
-- Generated: 2026-11-19 23:56
-- Model: New Model
-- Version: 1.0
-- Project: Name of the project
-- Author: Nikolas Moses Kaplan

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- -----------------------------------------------------
-- Schema staging
-- -----------------------------------------------------
DROP SCHEMA IF EXISTS `staging` ;

-- -----------------------------------------------------
-- Schema staging
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `staging` DEFAULT CHARACTER SET utf8mb4 ;
USE `staging` ;

-- -----------------------------------------------------
-- Table `staging`.`stg_autoempleo`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `staging`.`stg_autoempleo` (
  `pais` CHAR(4) NOT NULL,
  `anio` INT NOT NULL,
  `sexo` VARCHAR(6) NOT NULL,
  `tramo_edad` VARCHAR(5) NOT NULL,
  `grupo_edad` VARCHAR(6) NOT NULL,
  `indicador` VARCHAR(30) NOT NULL,
  `valor` DECIMAL(12,6) NULL DEFAULT NULL,
  `unidad` VARCHAR(10) NOT NULL,
  `fuente` VARCHAR(30) NOT NULL,
  `fiable` CHAR(2) NOT NULL,
  `nota` VARCHAR(10) NULL DEFAULT NULL)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `staging`.`stg_gem_pais`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `staging`.`stg_gem_pais` (
  `pais` CHAR(4) NOT NULL,
  `anio` INT NOT NULL,
  `sexo` VARCHAR(6) NOT NULL,
  `tramo_edad` VARCHAR(5) NOT NULL,
  `grupo_edad` VARCHAR(6) NOT NULL,
  `indicador` VARCHAR(30) NOT NULL,
  `valor` DECIMAL(12,6) NULL DEFAULT NULL,
  `unidad` VARCHAR(10) NOT NULL,
  `fuente` VARCHAR(30) NOT NULL,
  `fiable` CHAR(2) NOT NULL,
  `nota` VARCHAR(10) NULL DEFAULT NULL)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `staging`.`stg_gem_persona`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `staging`.`stg_gem_persona` (
  `pais` CHAR(4) NOT NULL,
  `anio` INT NOT NULL,
  `sexo` VARCHAR(6) NOT NULL,
  `tramo_edad` VARCHAR(5) NOT NULL,
  `grupo_edad` VARCHAR(6) NOT NULL,
  `indicador` VARCHAR(30) NOT NULL,
  `valor` DECIMAL(12,6) NULL DEFAULT NULL,
  `unidad` VARCHAR(10) NOT NULL,
  `fuente` VARCHAR(30) NOT NULL,
  `fiable` CHAR(2) NOT NULL,
  `nota` VARCHAR(10) NULL DEFAULT NULL)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `staging`.`stg_pobreza`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `staging`.`stg_pobreza` (
  `pais` CHAR(4) NOT NULL,
  `anio` INT NOT NULL,
  `sexo` VARCHAR(6) NOT NULL,
  `tramo_edad` VARCHAR(5) NOT NULL,
  `grupo_edad` VARCHAR(6) NOT NULL,
  `indicador` VARCHAR(30) NOT NULL,
  `valor` DECIMAL(12,6) NULL DEFAULT NULL,
  `unidad` VARCHAR(10) NOT NULL,
  `fuente` VARCHAR(30) NOT NULL,
  `fiable` CHAR(2) NOT NULL,
  `nota` VARCHAR(10) NULL DEFAULT NULL)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Las dimensiones y el hecho ancho, tal cual salen de f1 y f2 (27/11).
-- Sin claves a propósito. staging es donde aterrizan los datos, y las
-- reglas (claves primarias y foráneas) las pone el almacén al cargarlos.
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `staging`.`stg_territorio` (
  `pais` CHAR(4) NOT NULL,
  `codigo_eurostat` VARCHAR(10) NOT NULL,
  `nombre_gem` VARCHAR(45) NULL DEFAULT NULL,
  `nombre_es` VARCHAR(45) NOT NULL,
  `nombre_en` VARCHAR(45) NOT NULL,
  `id_wikidata` VARCHAR(10) NOT NULL,
  `capital` VARCHAR(45) NULL DEFAULT NULL,
  `es_agregado` CHAR(2) NOT NULL,
  `latitud` DECIMAL(9,6) NULL DEFAULT NULL,
  `longitud` DECIMAL(9,6) NULL DEFAULT NULL)
ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS `staging`.`stg_tiempo` (
  `anio` INT NOT NULL,
  `periodo` VARCHAR(15) NOT NULL)
ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS `staging`.`stg_perfil` (
  `sexo` VARCHAR(6) NOT NULL,
  `grupo_edad` VARCHAR(6) NOT NULL,
  `edad_min` INT NOT NULL,
  `edad_max` INT NOT NULL,
  `nota_edad` VARCHAR(255) NULL DEFAULT NULL)
ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS `staging`.`stg_emprendimiento` (
  `pais` CHAR(4) NOT NULL,
  `anio` INT NOT NULL,
  `sexo` VARCHAR(6) NOT NULL,
  `grupo_edad` VARCHAR(6) NOT NULL,
  `autonomos_miles` DECIMAL(8,1) NULL DEFAULT NULL,
  `ocupados_miles` DECIMAL(8,1) NULL DEFAULT NULL,
  `tasa_autoempleo` DECIMAL(5,2) NULL DEFAULT NULL,
  `tea_publicada` DECIMAL(5,2) NULL DEFAULT NULL,
  `tea_calculada` DECIMAL(9,6) NULL DEFAULT NULL,
  `encuestados` INT NULL DEFAULT NULL,
  `pobreza_asalariados` DECIMAL(5,2) NULL DEFAULT NULL,
  `pobreza_autonomos` DECIMAL(5,2) NULL DEFAULT NULL,
  `autonomos_miles_fiable` CHAR(2) NULL DEFAULT NULL,
  `ocupados_miles_fiable` CHAR(2) NULL DEFAULT NULL,
  `pobreza_asalariados_fiable` CHAR(2) NULL DEFAULT NULL,
  `pobreza_autonomos_fiable` CHAR(2) NULL DEFAULT NULL)
ENGINE = InnoDB;


SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
