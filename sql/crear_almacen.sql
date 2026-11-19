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
-- Schema almacen
-- -----------------------------------------------------
DROP SCHEMA IF EXISTS `almacen` ;

-- -----------------------------------------------------
-- Schema almacen
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `almacen` DEFAULT CHARACTER SET utf8mb4 ;
USE `almacen` ;

-- -----------------------------------------------------
-- Table `almacen`.`dim_territorio`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `almacen`.`dim_territorio` (
  `pais` CHAR(4) NOT NULL,
  `codigo_eurostat` VARCHAR(10) NOT NULL,
  `nombre_gem` VARCHAR(45) NULL DEFAULT NULL,
  `nombre_es` VARCHAR(45) NOT NULL,
  `nombre_en` VARCHAR(45) NOT NULL,
  `id_wikidata` VARCHAR(10) NOT NULL,
  `capital` VARCHAR(45) NULL DEFAULT NULL,
  `es_agregado` CHAR(2) NOT NULL,
  `latitud` DECIMAL(9,6) NULL DEFAULT NULL,
  `longitud` DECIMAL(9,6) NULL DEFAULT NULL,
  PRIMARY KEY (`pais`))
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `almacen`.`dim_tiempo`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `almacen`.`dim_tiempo` (
  `anio` INT NOT NULL,
  `periodo` VARCHAR(15) NOT NULL,
  PRIMARY KEY (`anio`))
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `almacen`.`dim_perfil`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `almacen`.`dim_perfil` (
  `sexo` VARCHAR(6) NOT NULL,
  `grupo_edad` VARCHAR(6) NOT NULL,
  `edad_min` INT NOT NULL,
  `edad_max` INT NOT NULL,
  `nota_edad` VARCHAR(255) NULL DEFAULT NULL,
  PRIMARY KEY (`sexo`, `grupo_edad`))
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `almacen`.`hecho_emprendimiento`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `almacen`.`hecho_emprendimiento` (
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
  `pobreza_autonomos_fiable` CHAR(2) NULL DEFAULT NULL,
  PRIMARY KEY (`pais`, `anio`, `sexo`, `grupo_edad`),
  INDEX `fk_hecho_tiempo` (`anio` ASC) VISIBLE,
  INDEX `fk_hecho_perfil` (`sexo` ASC, `grupo_edad` ASC) VISIBLE,
  CONSTRAINT `fk_hecho_territorio`
    FOREIGN KEY (`pais`)
    REFERENCES `almacen`.`dim_territorio` (`pais`),
  CONSTRAINT `fk_hecho_tiempo`
    FOREIGN KEY (`anio`)
    REFERENCES `almacen`.`dim_tiempo` (`anio`),
  CONSTRAINT `fk_hecho_perfil`
    FOREIGN KEY (`sexo` , `grupo_edad`)
    REFERENCES `almacen`.`dim_perfil` (`sexo` , `grupo_edad`))
ENGINE = InnoDB;


SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
