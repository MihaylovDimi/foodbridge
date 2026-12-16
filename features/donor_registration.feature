Feature: US-01 Register and log in as a donor
  As a donor
  I want to register and log in as a donor
  So that I can post surplus food

  Scenario: AC1 A donor registers with valid details
    Given I am on the donor registration page
    When I register with the username "greengrocer" and the email "shop@greengrocer.test"
    Then a donor account "greengrocer" is created
    And I am taken to the donor area

  Scenario: AC2 An email address can only be registered once
    Given an account already exists with the email "shop@greengrocer.test"
    And I am on the donor registration page
    When I register with the username "second" and the email "shop@greengrocer.test"
    Then I see the error "already exists"
    And no account "second" is created

  Scenario: AC4 A donor cannot open a charity page
    Given I am logged in as a donor
    When I open the charity area
    Then access is refused
